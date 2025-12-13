from rest_framework import serializers
from django.utils import timezone
from .models import Campaign, CampaignMessage
from apps.segments.serializers import SegmentListSerializer


class CampaignMessageSerializer(serializers.ModelSerializer):
    customer_phone = serializers.CharField(source='customer.phone', read_only=True)
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    
    class Meta:
        model = CampaignMessage
        fields = ['id', 'customer_phone', 'customer_name', 'content', 'status', 'error_message', 'sent_at']


class CampaignSerializer(serializers.ModelSerializer):
    segment_detail = SegmentListSerializer(source='segment', read_only=True)
    success_rate = serializers.FloatField(read_only=True)
    
    class Meta:
        model = Campaign
        fields = '__all__'
        read_only_fields = ['status', 'started_at', 'completed_at', 'total_recipients',
                           'sent_count', 'failed_count', 'created_at', 'updated_at']


class CampaignCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = ['name', 'description', 'segment', 'channel', 'message_template']


class CampaignScheduleSerializer(serializers.Serializer):
    scheduled_at = serializers.DateTimeField(required=False, allow_null=True)
    
    def validate_scheduled_at(self, value):
        if value and value < timezone.now():
            raise serializers.ValidationError("Scheduled time must be in the future")
        return value


class CampaignListSerializer(serializers.ModelSerializer):
    segment_name = serializers.CharField(source='segment.name', read_only=True)
    
    class Meta:
        model = Campaign
        fields = ['id', 'name', 'segment_name', 'channel', 'status',
                 'scheduled_at', 'total_recipients', 'sent_count', 'failed_count']


class CampaignStatsSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    status = serializers.CharField()
    channel = serializers.CharField()
    scheduled_at = serializers.DateTimeField(allow_null=True)
    started_at = serializers.DateTimeField(allow_null=True)
    completed_at = serializers.DateTimeField(allow_null=True)
    total_recipients = serializers.IntegerField()
    sent_count = serializers.IntegerField()
    failed_count = serializers.IntegerField()
    pending_count = serializers.IntegerField()
    success_rate = serializers.FloatField()
    duration_seconds = serializers.FloatField(allow_null=True)
