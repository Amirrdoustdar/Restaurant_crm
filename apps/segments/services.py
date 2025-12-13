from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from apps.customers.models import Customer
from .models import Segment


class SegmentationService:
    @staticmethod
    def get_customers_for_segment(segment):
        queryset = Customer.objects.all()
        now = timezone.now()
        
        if segment.min_orders is not None:
            queryset = queryset.filter(total_orders__gte=segment.min_orders)
        if segment.max_orders is not None:
            queryset = queryset.filter(total_orders__lte=segment.max_orders)
        if segment.min_total_spent is not None:
            queryset = queryset.filter(total_spent__gte=segment.min_total_spent)
        if segment.max_total_spent is not None:
            queryset = queryset.filter(total_spent__lte=segment.max_total_spent)
        if segment.min_days_since_order is not None:
            cutoff = now - timedelta(days=segment.min_days_since_order)
            queryset = queryset.filter(Q(last_order_date__lte=cutoff) | Q(last_order_date__isnull=True))
        if segment.max_days_since_order is not None:
            cutoff = now - timedelta(days=segment.max_days_since_order)
            queryset = queryset.filter(last_order_date__gte=cutoff)
        
        return queryset.distinct()
    
    @staticmethod
    def get_segment_count(segment):
        return SegmentationService.get_customers_for_segment(segment).count()
    
    @classmethod
    def create_default_segments(cls):
        defaults = [
            {'name': 'Inactive 30+ Days', 'segment_type': Segment.SegmentType.INACTIVE,
             'min_days_since_order': 30, 'min_orders': 1},
            {'name': 'New This Week', 'segment_type': Segment.SegmentType.NEW,
             'max_days_since_order': 7},
            {'name': 'Top Spenders', 'segment_type': Segment.SegmentType.TOP_SPENDER,
             'min_orders': 5, 'min_total_spent': 1000000},
            {'name': 'At Risk', 'segment_type': Segment.SegmentType.AT_RISK,
             'min_orders': 3, 'min_days_since_order': 14},
        ]
        created = []
        for data in defaults:
            segment, was_created = Segment.objects.get_or_create(name=data['name'], defaults=data)
            if was_created:
                created.append(segment)
        return created
