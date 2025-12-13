from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Segment
from .serializers import SegmentSerializer, SegmentListSerializer
from .services import SegmentationService
from apps.customers.serializers import CustomerListSerializer


class SegmentViewSet(viewsets.ModelViewSet):
    queryset = Segment.objects.filter(is_active=True)
    
    def get_serializer_class(self):
        if self.action == 'list':
            return SegmentListSerializer
        return SegmentSerializer
    
    @action(detail=True, methods=['get'])
    def customers(self, request, pk=None):
        segment = self.get_object()
        customers = SegmentationService.get_customers_for_segment(segment)
        page = self.paginate_queryset(customers)
        if page is not None:
            serializer = CustomerListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        return Response(CustomerListSerializer(customers, many=True).data)
    
    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        segment = self.get_object()
        customers = SegmentationService.get_customers_for_segment(segment)
        return Response({
            'segment': SegmentSerializer(segment).data,
            'total_customers': customers.count(),
            'sample_customers': CustomerListSerializer(customers[:5], many=True).data
        })
    
    @action(detail=False, methods=['post'], url_path='create-defaults')
    def create_defaults(self, request):
        created = SegmentationService.create_default_segments()
        return Response({
            'message': f'Created {len(created)} default segments',
            'segments': SegmentListSerializer(created, many=True).data
        })
