from rest_framework import serializers
from .models import Segment
from .services import SegmentationService


class SegmentSerializer(serializers.ModelSerializer):
    customer_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Segment
        fields = '__all__'
    
    def get_customer_count(self, obj):
        return SegmentationService.get_segment_count(obj)


class SegmentListSerializer(serializers.ModelSerializer):
    customer_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Segment
        fields = ['id', 'name', 'segment_type', 'is_active', 'customer_count']
    
    def get_customer_count(self, obj):
        return SegmentationService.get_segment_count(obj)
