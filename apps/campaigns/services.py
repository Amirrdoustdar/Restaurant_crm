import uuid
import logging
import random
from django.db import transaction
from django.utils import timezone
from .models import Campaign, CampaignMessage
from apps.segments.services import SegmentationService

logger = logging.getLogger(__name__)


class CampaignService:
    @staticmethod
    def schedule_campaign(campaign, scheduled_at=None):
        if not campaign.is_executable:
            raise ValueError(f"Campaign cannot be scheduled")
        campaign.scheduled_at = scheduled_at or timezone.now()
        campaign.status = Campaign.Status.SCHEDULED
        campaign.execution_id = f"exec_{campaign.id}_{uuid.uuid4().hex[:8]}"
        campaign.save()
        return campaign
    
    @staticmethod
    @transaction.atomic
    def prepare_campaign(campaign):
        customers = SegmentationService.get_customers_for_segment(campaign.segment)
        messages = []
        for customer in customers:
            content = CampaignService._render_message(campaign.message_template, customer)
            messages.append(CampaignMessage(
                campaign=campaign, customer=customer,
                content=content, status=CampaignMessage.Status.PENDING
            ))
        CampaignMessage.objects.bulk_create(messages, ignore_conflicts=True)
        
        campaign.total_recipients = len(messages)
        campaign.status = Campaign.Status.RUNNING
        campaign.started_at = timezone.now()
        campaign.save()
        return len(messages)
    
    @staticmethod
    def _render_message(template, customer):
        return template.format(
            first_name=customer.first_name,
            last_name=customer.last_name,
            full_name=customer.full_name,
            phone=customer.phone
        )
    
    @staticmethod
    def send_message(message):
        try:
            logger.info(f"[MOCK] Sending to {message.customer.phone}: {message.content[:50]}...")
            if random.random() < 0.02:
                raise Exception("Simulated failure")
            message.status = CampaignMessage.Status.SENT
            message.sent_at = timezone.now()
            message.save()
            return True
        except Exception as e:
            message.status = CampaignMessage.Status.FAILED
            message.error_message = str(e)
            message.retry_count += 1
            message.save()
            return False
    
    @staticmethod
    def finalize_campaign(campaign):
        campaign.sent_count = campaign.messages.filter(status=CampaignMessage.Status.SENT).count()
        campaign.failed_count = campaign.messages.filter(status=CampaignMessage.Status.FAILED).count()
        campaign.completed_at = timezone.now()
        campaign.status = Campaign.Status.COMPLETED
        campaign.save()
        return campaign
    
    @staticmethod
    def get_campaign_stats(campaign):
        return {
            'id': campaign.id,
            'name': campaign.name,
            'status': campaign.status,
            'channel': campaign.channel,
            'scheduled_at': campaign.scheduled_at,
            'started_at': campaign.started_at,
            'completed_at': campaign.completed_at,
            'total_recipients': campaign.total_recipients,
            'sent_count': campaign.sent_count,
            'failed_count': campaign.failed_count,
            'pending_count': campaign.total_recipients - campaign.sent_count - campaign.failed_count,
            'success_rate': campaign.success_rate,
            'duration_seconds': (
                (campaign.completed_at - campaign.started_at).total_seconds()
                if campaign.completed_at and campaign.started_at else None
            ),
        }
