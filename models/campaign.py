from sqlalchemy import Column, String, Float, DateTime, Boolean, Integer, Text, JSON
from sqlalchemy.sql import func
from database import Base


class Campaign(Base):
    """Campaign model for storing Meta ad campaigns."""
    
    __tablename__ = "campaigns"
    
    id = Column(Integer, primary_key=True, index=True)
    meta_campaign_id = Column(String(255), unique=True, index=True, nullable=True)
    
    # Campaign Details
    name = Column(String(255), nullable=False)
    objective = Column(String(100), nullable=False)  # REACH, TRAFFIC, CONVERSIONS, etc.
    status = Column(String(50), default="DRAFT")  # DRAFT, ACTIVE, PAUSED, DELETED
    
    # Budget & Schedule
    daily_budget = Column(Float, nullable=True)
    lifetime_budget = Column(Float, nullable=True)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    
    # Optimization
    bid_strategy = Column(String(100), nullable=True)
    buying_type = Column(String(50), default="AUCTION")
    
    # Additional Settings
    special_ad_categories = Column(JSON, nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(String(255), nullable=True)
    
    # Performance Tracking
    is_active = Column(Boolean, default=True)
    last_synced_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Campaign(id={self.id}, name='{self.name}', status='{self.status}')>"
