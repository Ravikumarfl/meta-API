from sqlalchemy import Column, String, Float, DateTime, Integer, ForeignKey
from sqlalchemy.sql import func
from database import Base


class Performance(Base):
    """Performance metrics model for tracking ad performance."""
    
    __tablename__ = "performance_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Reference (can be campaign, adset, or ad)
    entity_type = Column(String(50), nullable=False)  # CAMPAIGN, ADSET, AD
    entity_id = Column(Integer, nullable=False)  # Local DB ID
    meta_entity_id = Column(String(255), nullable=False)  # Meta ID
    
    # Time Period
    date = Column(DateTime, nullable=False)
    
    # Delivery Metrics
    impressions = Column(Integer, default=0)
    reach = Column(Integer, default=0)
    frequency = Column(Float, default=0.0)
    
    # Engagement Metrics
    clicks = Column(Integer, default=0)
    ctr = Column(Float, default=0.0)  # Click-through rate
    unique_clicks = Column(Integer, default=0)
    
    # Conversion Metrics
    conversions = Column(Integer, default=0)
    conversion_rate = Column(Float, default=0.0)
    
    # Cost Metrics
    spend = Column(Float, default=0.0)
    cpc = Column(Float, default=0.0)  # Cost per click
    cpm = Column(Float, default=0.0)  # Cost per 1000 impressions
    cpa = Column(Float, default=0.0)  # Cost per acquisition
    
    # Video Metrics (if applicable)
    video_views = Column(Integer, default=0)
    video_view_rate = Column(Float, default=0.0)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Performance(entity_type='{self.entity_type}', entity_id={self.entity_id}, date={self.date})>"
