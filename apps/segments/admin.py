from django.contrib import admin
from .models import Segment

@admin.register(Segment)
class SegmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'segment_type', 'is_active']
