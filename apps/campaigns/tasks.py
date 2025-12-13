import logging
from celery import shared_task
from .models import Campaign, CampaignMessage
from .services import CampaignService

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def execute_campaign(self, campaign_id, execution_id=None):
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        
        if execution_id and campaign.execution_id != execution_id:
            return {'status': 'skipped', 'reason': 'execution_id_mismatch'}
        
        if campaign.status in [Campaign.Status.RUNNING, Campaign.Status.COMPLETED]:
            return {'status': 'skipped', 'reason': f'already_{campaign.status}'}
        
        recipient_count = CampaignService.prepare_campaign(campaign)
        
        if recipient_count == 0:
            campaign.status = Campaign.Status.COMPLETED
            campaign.save()
            return {'status': 'completed', 'recipients': 0}
        
        messages = CampaignMessage.objects.filter(
            campaign=campaign, status=CampaignMessage.Status.PENDING
        )
        for message in messages:
            CampaignService.send_message(message)
        
        CampaignService.finalize_campaign(campaign)
        return CampaignService.get_campaign_stats(campaign)
        
    except Campaign.DoesNotExist:
        return {'status': 'error', 'reason': 'campaign_not_found'}
    except Exception as e:
        logger.error(f"Campaign {campaign_id} failed: {e}")
        raise


@shared_task
def retry_failed_messages(campaign_id, max_retries=3):
    failed = CampaignMessage.objects.filter(
        campaign_id=campaign_id,
        status=CampaignMessage.Status.FAILED,
        retry_count__lt=max_retries
    )
    retried = succeeded = 0
    for message in failed:
        message.status = CampaignMessage.Status.PENDING
        message.save()
        if CampaignService.send_message(message):
            succeeded += 1
        retried += 1
    
    if retried > 0:
        campaign = Campaign.objects.get(id=campaign_id)
        CampaignService.finalize_campaign(campaign)
    
    return {'retried': retried, 'succeeded': succeeded}
