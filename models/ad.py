from sqlalchemy import Column, String, Float, DateTime, Integer, ForeignKey
from sqlalchemy.sql import func
from database import Base


class Ad(Base):
    """Ad model for storing Meta ads."""
    
    __tablename__ = "ads"
    
    id = Column(Integer, primary_key=True, index=True)
    meta_ad_id = Column(String(255), unique=True, index=True, nullable=True)
    
    adset_id = Column(Integer, ForeignKey("adsets.id"), nullable=False)
    creative_id = Column(Integer, ForeignKey("creatives.id"), nullable=False)
    
    # Ad Details
    name = Column(String(255), nullable=False)
    status = Column(String(50), default="DRAFT")  # DRAFT, ACTIVE, PAUSED, DELETED
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Performance Tracking
    last_synced_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Ad(id={self.id}, name='{self.name}', status='{self.status}')>"
