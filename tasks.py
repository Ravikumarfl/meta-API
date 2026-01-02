from celery import Celery
from config import get_settings
from database import SessionLocal
from services import MonitoringService, CampaignService
from models import Campaign
from loguru import logger

settings = get_settings()

# Create Celery app
celery_app = Celery(
    "meta_ads_automation",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)


@celery_app.task(name="sync_all_campaign_performance")
def sync_all_campaign_performance():
    """
    Periodic task to sync performance metrics for all active campaigns.
    This should be scheduled to run every 5 minutes or as configured.
    """
    logger.info("Starting performance sync for all campaigns...")
    
    db = SessionLocal()
    try:
        campaign_service = CampaignService(db)
        monitoring_service = MonitoringService(db)
        
        # Get all active campaigns with Meta IDs
        campaigns = db.query(Campaign).filter(
            Campaign.is_active == True,
            Campaign.meta_campaign_id.isnot(None)
        ).all()
        
        synced_count = 0
        for campaign in campaigns:
            try:
                monitoring_service.sync_performance_metrics(
                    campaign.meta_campaign_id,
                    "CAMPAIGN",
                    campaign.id
                )
                synced_count += 1
            except Exception as e:
                logger.error(f"Error syncing campaign {campaign.id}: {str(e)}")
        
        logger.info(f"Performance sync completed. Synced {synced_count}/{len(campaigns)} campaigns")
        return {"synced": synced_count, "total": len(campaigns)}
        
    except Exception as e:
        logger.error(f"Error in performance sync task: {str(e)}")
        raise
    finally:
        db.close()


@celery_app.task(name="check_performance_alerts")
def check_performance_alerts():
    """
    Periodic task to check for performance alerts and take automated actions.
    """
    logger.info("Checking performance alerts...")
    
    db = SessionLocal()
    try:
        monitoring_service = MonitoringService(db)
        campaign_service = CampaignService(db)
        
        # Get all active campaigns
        campaigns = db.query(Campaign).filter(
            Campaign.is_active == True,
            Campaign.meta_campaign_id.isnot(None),
            Campaign.status == 'ACTIVE'
        ).all()
        
        alerts_found = 0
        for campaign in campaigns:
            try:
                alerts = monitoring_service.check_performance_alerts("CAMPAIGN", campaign.id)
                
                if alerts and settings.enable_auto_optimization:
                    logger.warning(f"Alerts found for campaign {campaign.id}: {alerts}")
                    alerts_found += len(alerts)
                    
                    # Auto-pause if severe issues
                    for alert in alerts:
                        if alert['severity'] == 'WARNING':
                            logger.info(f"Auto-pausing campaign {campaign.id} due to {alert['type']}")
                            campaign_service.update_campaign(campaign.id, {"status": "PAUSED"})
                            break
                            
            except Exception as e:
                logger.error(f"Error checking alerts for campaign {campaign.id}: {str(e)}")
        
        logger.info(f"Alert check completed. Found {alerts_found} alerts")
        return {"alerts_found": alerts_found}
        
    except Exception as e:
        logger.error(f"Error in alert check task: {str(e)}")
        raise
    finally:
        db.close()


# Configure periodic tasks
celery_app.conf.beat_schedule = {
    'sync-performance-every-5-minutes': {
        'task': 'sync_all_campaign_performance',
        'schedule': settings.performance_sync_interval,
    },
    'check-alerts-every-10-minutes': {
        'task': 'check_performance_alerts',
        'schedule': 600.0,  # 10 minutes
    },
}
