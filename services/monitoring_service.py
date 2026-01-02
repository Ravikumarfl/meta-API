from sqlalchemy.orm import Session
from models import Performance
from services.meta_api import get_meta_api_service
from typing import List, Dict, Any
from datetime import datetime, timedelta
from loguru import logger


class MonitoringService:
    """Service for monitoring campaign performance in real-time."""
    
    def __init__(self, db: Session):
        self.db = db
        self.meta_api = get_meta_api_service()
    
    def sync_performance_metrics(self, entity_id: str, entity_type: str, 
                                  local_id: int, date_preset: str = 'today') -> Performance:
        """
        Sync performance metrics from Meta API.
        
        Args:
            entity_id: Meta entity ID
            entity_type: Type (CAMPAIGN, ADSET, AD)
            local_id: Local database ID
            date_preset: Date range for metrics
        """
        try:
            # Get insights from Meta
            insights = self.meta_api.get_insights(entity_id, entity_type.lower(), date_preset)
            
            if not insights:
                logger.warning(f"No insights available for {entity_type} {entity_id}")
                return None
            
            # Check if performance record exists for today
            today = datetime.utcnow().date()
            performance = self.db.query(Performance).filter(
                Performance.entity_type == entity_type,
                Performance.entity_id == local_id,
                Performance.date >= today
            ).first()
            
            if not performance:
                performance = Performance(
                    entity_type=entity_type,
                    entity_id=local_id,
                    meta_entity_id=entity_id,
                    date=datetime.utcnow()
                )
                self.db.add(performance)
            
            # Update metrics
            performance.impressions = int(insights.get('impressions', 0))
            performance.reach = int(insights.get('reach', 0))
            performance.frequency = float(insights.get('frequency', 0))
            performance.clicks = int(insights.get('clicks', 0))
            performance.ctr = float(insights.get('ctr', 0))
            performance.unique_clicks = int(insights.get('unique_clicks', 0))
            performance.spend = float(insights.get('spend', 0))
            performance.cpc = float(insights.get('cpc', 0))
            performance.cpm = float(insights.get('cpm', 0))
            
            # Handle conversions if available
            if 'conversions' in insights:
                performance.conversions = int(insights.get('conversions', 0))
            if 'cost_per_conversion' in insights:
                performance.cpa = float(insights.get('cost_per_conversion', 0))
            
            self.db.commit()
            self.db.refresh(performance)
            
            logger.info(f"Performance synced for {entity_type} {local_id}")
            return performance
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error syncing performance: {str(e)}")
            raise
    
    def get_performance_history(self, entity_type: str, entity_id: int, 
                                 days: int = 7) -> List[Performance]:
        """Get performance history for an entity."""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        return self.db.query(Performance).filter(
            Performance.entity_type == entity_type,
            Performance.entity_id == entity_id,
            Performance.date >= start_date
        ).order_by(Performance.date.desc()).all()
    
    def get_latest_performance(self, entity_type: str, entity_id: int) -> Performance:
        """Get latest performance metrics for an entity."""
        return self.db.query(Performance).filter(
            Performance.entity_type == entity_type,
            Performance.entity_id == entity_id
        ).order_by(Performance.date.desc()).first()
    
    def check_performance_alerts(self, entity_type: str, entity_id: int) -> List[Dict[str, Any]]:
        """Check for performance alerts based on thresholds."""
        alerts = []
        
        performance = self.get_latest_performance(entity_type, entity_id)
        if not performance:
            return alerts
        
        # Check CPA threshold
        from config import get_settings
        settings = get_settings()
        
        if performance.cpa > settings.auto_pause_threshold_cpa:
            alerts.append({
                'type': 'HIGH_CPA',
                'message': f'CPA (${performance.cpa:.2f}) exceeds threshold (${settings.auto_pause_threshold_cpa:.2f})',
                'severity': 'WARNING',
                'metric': 'cpa',
                'value': performance.cpa,
                'threshold': settings.auto_pause_threshold_cpa
            })
        
        # Check CTR threshold
        if performance.ctr < settings.auto_pause_threshold_ctr:
            alerts.append({
                'type': 'LOW_CTR',
                'message': f'CTR ({performance.ctr:.2f}%) is below threshold ({settings.auto_pause_threshold_ctr:.2f}%)',
                'severity': 'WARNING',
                'metric': 'ctr',
                'value': performance.ctr,
                'threshold': settings.auto_pause_threshold_ctr
            })
        
        return alerts
