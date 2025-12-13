from django.db import models


class Segment(models.Model):
    class SegmentType(models.TextChoices):
        INACTIVE = 'inactive', 'Inactive Customers'
        NEW = 'new', 'New Customers'
        TOP_SPENDER = 'top_spender', 'Top Spenders'
        FREQUENT = 'frequent', 'Frequent Customers'
        AT_RISK = 'at_risk', 'At Risk'
        CUSTOM = 'custom', 'Custom'
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    segment_type = models.CharField(max_length=20, choices=SegmentType.choices, default=SegmentType.CUSTOM)
    
    min_orders = models.PositiveIntegerField(null=True, blank=True)
    max_orders = models.PositiveIntegerField(null=True, blank=True)
    min_total_spent = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)
    max_total_spent = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)
    min_days_since_order = models.PositiveIntegerField(null=True, blank=True)
    max_days_since_order = models.PositiveIntegerField(null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
