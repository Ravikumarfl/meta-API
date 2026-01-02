from sqlalchemy.orm import Session
from models import AdSet
from services.meta_api import get_meta_api_service
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger


class AdSetService:
    """Service for managing ad sets."""
    
    def __init__(self, db: Session):
        self.db = db
        self.meta_api = get_meta_api_service()
    
    def create_adset(self, adset_data: Dict[str, Any]) -> AdSet:
        """Create a new ad set in database."""
        try:
            adset = AdSet(
                campaign_id=adset_data['campaign_id'],
                name=adset_data['name'],
                status='DRAFT',
                daily_budget=adset_data.get('daily_budget'),
                lifetime_budget=adset_data.get('lifetime_budget'),
                start_time=adset_data.get('start_time'),
                end_time=adset_data.get('end_time'),
                targeting=adset_data.get('targeting'),
                optimization_goal=adset_data.get('optimization_goal'),
                billing_event=adset_data.get('billing_event'),
                bid_amount=adset_data.get('bid_amount'),
                placement=adset_data.get('placement')
            )
            
            self.db.add(adset)
            self.db.commit()
            self.db.refresh(adset)
            
            logger.info(f"Ad set created in database: {adset.id}")
            return adset
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating ad set: {str(e)}")
            raise
    
    def publish_adset(self, adset_id: int, meta_campaign_id: str) -> AdSet:
        """Publish ad set to Meta."""
        try:
            adset = self.db.query(AdSet).filter(AdSet.id == adset_id).first()
            if not adset:
                raise ValueError(f"Ad set {adset_id} not found")
            
            # Create in Meta
            meta_adset_data = {
                'name': adset.name,
                'campaign_id': meta_campaign_id,
                'status': 'PAUSED',
                'daily_budget': adset.daily_budget,
                'lifetime_budget': adset.lifetime_budget,
                'start_time': adset.start_time.isoformat() if adset.start_time else None,
                'end_time': adset.end_time.isoformat() if adset.end_time else None,
                'targeting': adset.targeting or {},
                'optimization_goal': adset.optimization_goal,
                'billing_event': adset.billing_event,
                'bid_amount': adset.bid_amount
            }
            
            meta_adset_id = self.meta_api.create_adset(meta_adset_data)
            
            # Update database
            adset.meta_adset_id = meta_adset_id
            adset.status = 'PAUSED'
            adset.last_synced_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(adset)
            
            logger.info(f"Ad set published to Meta: {meta_adset_id}")
            return adset
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error publishing ad set: {str(e)}")
            raise
    
    def get_adset(self, adset_id: int) -> Optional[AdSet]:
        """Get ad set by ID."""
        return self.db.query(AdSet).filter(AdSet.id == adset_id).first()
    
    def list_adsets(self, campaign_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[AdSet]:
        """List ad sets, optionally filtered by campaign."""
        query = self.db.query(AdSet).filter(AdSet.is_active == True)
        if campaign_id:
            query = query.filter(AdSet.campaign_id == campaign_id)
        return query.offset(skip).limit(limit).all()
    
    def update_adset(self, adset_id: int, update_data: Dict[str, Any]) -> AdSet:
        """Update ad set."""
        try:
            adset = self.db.query(AdSet).filter(AdSet.id == adset_id).first()
            if not adset:
                raise ValueError(f"Ad set {adset_id} not found")
            
            # Update database
            for key, value in update_data.items():
                if hasattr(adset, key):
                    setattr(adset, key, value)
            
            self.db.commit()
            self.db.refresh(adset)
            
            logger.info(f"Ad set updated: {adset_id}")
            return adset
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating ad set: {str(e)}")
            raise
