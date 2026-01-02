from sqlalchemy import Column, String, Float, DateTime, Boolean, Integer, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class AdSet(Base):
    """Ad Set model for storing Meta ad sets."""
    
    __tablename__ = "adsets"
    
    id = Column(Integer, primary_key=True, index=True)
    meta_adset_id = Column(String(255), unique=True, index=True, nullable=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    
    # Ad Set Details
    name = Column(String(255), nullable=False)
    status = Column(String(50), default="DRAFT")  # DRAFT, ACTIVE, PAUSED, DELETED
    
    # Budget & Schedule
    daily_budget = Column(Float, nullable=True)
    lifetime_budget = Column(Float, nullable=True)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    
    # Targeting
    targeting = Column(JSON, nullable=True)  # Age, gender, locations, interests, etc.
    
    # Optimization & Delivery
    optimization_goal = Column(String(100), nullable=True)  # REACH, IMPRESSIONS, LINK_CLICKS, etc.
    billing_event = Column(String(100), nullable=True)  # IMPRESSIONS, LINK_CLICKS, etc.
    bid_amount = Column(Float, nullable=True)
    
    # Placement
    placement = Column(JSON, nullable=True)  # Facebook, Instagram, Audience Network, etc.
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Performance Tracking
    is_active = Column(Boolean, default=True)
    last_synced_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<AdSet(id={self.id}, name='{self.name}', status='{self.status}')>"
