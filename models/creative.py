from sqlalchemy import Column, String, Float, DateTime, Boolean, Integer, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from database import Base


class Creative(Base):
    """Creative model for storing ad creatives."""
    
    __tablename__ = "creatives"
    
    id = Column(Integer, primary_key=True, index=True)
    meta_creative_id = Column(String(255), unique=True, index=True, nullable=True)
    
    # Creative Details
    name = Column(String(255), nullable=False)
    title = Column(String(255), nullable=True)
    body = Column(Text, nullable=True)
    call_to_action_type = Column(String(100), nullable=True)  # LEARN_MORE, SHOP_NOW, etc.
    
    # Media
    image_url = Column(String(500), nullable=True)
    image_hash = Column(String(255), nullable=True)
    video_url = Column(String(500), nullable=True)
    video_id = Column(String(255), nullable=True)
    
    # Link
    link_url = Column(String(500), nullable=True)
    link_caption = Column(String(255), nullable=True)
    link_description = Column(Text, nullable=True)
    
    # Additional Data
    object_story_spec = Column(JSON, nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Status
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Creative(id={self.id}, name='{self.name}')>"
