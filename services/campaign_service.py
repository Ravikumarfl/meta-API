from sqlalchemy.orm import Session
from models import Campaign
from services.meta_api import get_meta_api_service
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger


class CampaignService:
    """Service for managing campaigns."""
    
    def __init__(self, db: Session):
        self.db = db
        self.meta_api = get_meta_api_service()
    
    def create_campaign(self, campaign_data: Dict[str, Any]) -> Campaign:
        """Create a new campaign in database and Meta."""
        try:
            # Create in database first
            campaign = Campaign(
                name=campaign_data['name'],
                objective=campaign_data['objective'],
                status='DRAFT',
                daily_budget=campaign_data.get('daily_budget'),
                lifetime_budget=campaign_data.get('lifetime_budget'),
                start_time=campaign_data.get('start_time'),
                end_time=campaign_data.get('end_time'),
                bid_strategy=campaign_data.get('bid_strategy'),
                buying_type=campaign_data.get('buying_type', 'AUCTION'),
                special_ad_categories=campaign_data.get('special_ad_categories'),
                created_by=campaign_data.get('created_by')
            )
            
            self.db.add(campaign)
            self.db.commit()
            self.db.refresh(campaign)
            
            logger.info(f"Campaign created in database: {campaign.id}")
            return campaign
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating campaign: {str(e)}")
            raise
    
    def publish_campaign(self, campaign_id: int) -> Campaign:
        """Publish campaign to Meta."""
        try:
            campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                raise ValueError(f"Campaign {campaign_id} not found")
            
            # Create in Meta
            meta_campaign_data = {
                'name': campaign.name,
                'objective': campaign.objective,
                'status': 'PAUSED',  # Start paused for safety
                'daily_budget': campaign.daily_budget,
                'lifetime_budget': campaign.lifetime_budget,
                'special_ad_categories': campaign.special_ad_categories or []
            }
            
            meta_campaign_id = self.meta_api.create_campaign(meta_campaign_data)
            
            # Update database with Meta ID
            campaign.meta_campaign_id = meta_campaign_id
            campaign.status = 'PAUSED'
            campaign.last_synced_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(campaign)
            
            logger.info(f"Campaign published to Meta: {meta_campaign_id}")
            return campaign
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error publishing campaign: {str(e)}")
            raise
    
    def update_campaign(self, campaign_id: int, update_data: Dict[str, Any]) -> Campaign:
        """Update campaign in database and Meta."""
        try:
            campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                raise ValueError(f"Campaign {campaign_id} not found")
            
            # Update database
            for key, value in update_data.items():
                if hasattr(campaign, key):
                    setattr(campaign, key, value)
            
            self.db.commit()
            
            # Update in Meta if published
            if campaign.meta_campaign_id:
                self.meta_api.update_campaign(campaign.meta_campaign_id, update_data)
                campaign.last_synced_at = datetime.utcnow()
                self.db.commit()
            
            self.db.refresh(campaign)
            logger.info(f"Campaign updated: {campaign_id}")
            return campaign
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating campaign: {str(e)}")
            raise
    
    def get_campaign(self, campaign_id: int) -> Optional[Campaign]:
        """Get campaign by ID."""
        return self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
    
    def list_campaigns(self, skip: int = 0, limit: int = 100) -> List[Campaign]:
        """List all campaigns."""
        return self.db.query(Campaign).filter(Campaign.is_active == True).offset(skip).limit(limit).all()
    
    def delete_campaign(self, campaign_id: int) -> bool:
        """Soft delete campaign."""
        try:
            campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                raise ValueError(f"Campaign {campaign_id} not found")
            
            # Delete in Meta if published
            if campaign.meta_campaign_id:
                self.meta_api.delete_campaign(campaign.meta_campaign_id)
            
            # Soft delete in database
            campaign.is_active = False
            campaign.status = 'DELETED'
            
            self.db.commit()
            logger.info(f"Campaign deleted: {campaign_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting campaign: {str(e)}")
            raise
    
    def sync_campaign_from_meta(self, campaign_id: int) -> Campaign:
        """Sync campaign data from Meta."""
        try:
            campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign or not campaign.meta_campaign_id:
                raise ValueError(f"Campaign {campaign_id} not found or not published")
            
            # Get data from Meta
            meta_data = self.meta_api.get_campaign(campaign.meta_campaign_id)
            
            # Update database
            campaign.name = meta_data.get('name', campaign.name)
            campaign.status = meta_data.get('status', campaign.status)
            campaign.last_synced_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(campaign)
            
            logger.info(f"Campaign synced from Meta: {campaign_id}")
            return campaign
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error syncing campaign: {str(e)}")
            raise
