from django.db import models
from django.utils import timezone


class Campaign(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        SCHEDULED = 'scheduled', 'Scheduled'
        RUNNING = 'running', 'Running'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'
        CANCELLED = 'cancelled', 'Cancelled'
    
    class ChannelType(models.TextChoices):
        SMS = 'sms', 'SMS'
        EMAIL = 'email', 'Email'
        PUSH = 'push', 'Push Notification'
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    segment = models.ForeignKey('segments.Segment', on_delete=models.PROTECT, related_name='campaigns')
    channel = models.CharField(max_length=20, choices=ChannelType.choices, default=ChannelType.SMS)
    message_template = models.TextField()
    
    scheduled_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    total_recipients = models.PositiveIntegerField(default=0)
    sent_count = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    execution_id = models.CharField(max_length=100, null=True, blank=True, unique=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.status})"
    
    @property
    def is_executable(self):
        return self.status in [self.Status.DRAFT, self.Status.SCHEDULED]
    
    @property
    def success_rate(self):
        if self.total_recipients == 0:
            return 0
        return (self.sent_count / self.total_recipients) * 100


class CampaignMessage(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SENT = 'sent', 'Sent'
        DELIVERED = 'delivered', 'Delivered'
        FAILED = 'failed', 'Failed'
    
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='messages')
    customer = models.ForeignKey('customers.Customer', on_delete=models.CASCADE)
    content = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    error_message = models.TextField(blank=True)
    retry_count = models.PositiveIntegerField(default=0)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['campaign', 'customer']
