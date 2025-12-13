from django.contrib import admin
from .models import Campaign, CampaignMessage

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'segment', 'status', 'total_recipients', 'sent_count']
    list_filter = ['status', 'channel']

@admin.register(CampaignMessage)
class CampaignMessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'campaign', 'customer', 'status', 'sent_at']
    list_filter = ['status']
