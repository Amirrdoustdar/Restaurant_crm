from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Campaign, CampaignMessage
from .serializers import (
    CampaignSerializer, CampaignCreateSerializer, CampaignListSerializer,
    CampaignScheduleSerializer, CampaignStatsSerializer, CampaignMessageSerializer
)
from .services import CampaignService
from .tasks import execute_campaign, retry_failed_messages


class CampaignViewSet(viewsets.ModelViewSet):
    queryset = Campaign.objects.select_related('segment')
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'channel', 'segment']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CampaignCreateSerializer
        if self.action == 'list':
            return CampaignListSerializer
        if self.action == 'schedule':
            return CampaignScheduleSerializer
        return CampaignSerializer
    
    @action(detail=True, methods=['post'])
    def schedule(self, request, pk=None):
        campaign = self.get_object()
        if not campaign.is_executable:
            return Response({'error': f'Campaign cannot be scheduled (status: {campaign.status})'},
                          status=status.HTTP_400_BAD_REQUEST)
        
        serializer = CampaignScheduleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        scheduled_at = serializer.validated_data.get('scheduled_at')
        campaign = CampaignService.schedule_campaign(campaign, scheduled_at)
        
        if not scheduled_at:
            execute_campaign.delay(campaign.id, campaign.execution_id)
        
        return Response(CampaignSerializer(campaign).data)
    
    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        campaign = self.get_object()
        if not campaign.is_executable:
            return Response({'error': f'Campaign cannot be executed (status: {campaign.status})'},
                          status=status.HTTP_400_BAD_REQUEST)
        
        campaign = CampaignService.schedule_campaign(campaign)
        task = execute_campaign.delay(campaign.id, campaign.execution_id)
        
        return Response({
            'message': 'Campaign execution started',
            'campaign': CampaignSerializer(campaign).data,
            'task_id': task.id
        })
    
    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        campaign = self.get_object()
        stats = CampaignService.get_campaign_stats(campaign)
        return Response(CampaignStatsSerializer(stats).data)
    
    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        campaign = self.get_object()
        messages = campaign.messages.select_related('customer')
        message_status = request.query_params.get('status')
        if message_status:
            messages = messages.filter(status=message_status)
        
        page = self.paginate_queryset(messages)
        if page is not None:
            return self.get_paginated_response(CampaignMessageSerializer(page, many=True).data)
        return Response(CampaignMessageSerializer(messages, many=True).data)
    
    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        campaign = self.get_object()
        failed_count = campaign.messages.filter(status=CampaignMessage.Status.FAILED).count()
        
        if failed_count == 0:
            return Response({'message': 'No failed messages to retry'})
        
        task = retry_failed_messages.delay(campaign.id)
        return Response({'message': f'Retrying {failed_count} failed messages', 'task_id': task.id})
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        campaign = self.get_object()
        if campaign.status not in [Campaign.Status.SCHEDULED, Campaign.Status.RUNNING]:
            return Response({'error': f'Cannot cancel campaign with status: {campaign.status}'},
                          status=status.HTTP_400_BAD_REQUEST)
        campaign.status = Campaign.Status.CANCELLED
        campaign.save()
        return Response(CampaignSerializer(campaign).data)
