from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class CampaignCreate(BaseModel):
    """Schema for creating a campaign."""
    name: str = Field(..., min_length=1, max_length=255)
    objective: str = Field(..., description="Campaign objective (REACH, TRAFFIC, CONVERSIONS, etc.)")
    daily_budget: Optional[float] = Field(None, gt=0)
    lifetime_budget: Optional[float] = Field(None, gt=0)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    bid_strategy: Optional[str] = None
    buying_type: str = "AUCTION"
    special_ad_categories: Optional[List[str]] = []
    created_by: Optional[str] = None


class CampaignUpdate(BaseModel):
    """Schema for updating a campaign."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    status: Optional[str] = None
    daily_budget: Optional[float] = Field(None, gt=0)
    lifetime_budget: Optional[float] = Field(None, gt=0)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class CampaignResponse(BaseModel):
    """Schema for campaign response."""
    id: int
    meta_campaign_id: Optional[str]
    name: str
    objective: str
    status: str
    daily_budget: Optional[float]
    lifetime_budget: Optional[float]
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    is_active: bool
    
    class Config:
        from_attributes = True


class AdSetCreate(BaseModel):
    """Schema for creating an ad set."""
    campaign_id: int
    name: str = Field(..., min_length=1, max_length=255)
    daily_budget: Optional[float] = Field(None, gt=0)
    lifetime_budget: Optional[float] = Field(None, gt=0)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    targeting: Optional[Dict[str, Any]] = {}
    optimization_goal: Optional[str] = "REACH"
    billing_event: Optional[str] = "IMPRESSIONS"
    bid_amount: Optional[float] = None
    placement: Optional[Dict[str, Any]] = None


class AdSetResponse(BaseModel):
    """Schema for ad set response."""
    id: int
    meta_adset_id: Optional[str]
    campaign_id: int
    name: str
    status: str
    daily_budget: Optional[float]
    lifetime_budget: Optional[float]
    targeting: Optional[Dict[str, Any]]
    optimization_goal: Optional[str]
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


class CreativeCreate(BaseModel):
    """Schema for creating a creative."""
    name: str = Field(..., min_length=1, max_length=255)
    title: Optional[str] = None
    body: Optional[str] = None
    call_to_action_type: Optional[str] = "LEARN_MORE"
    link_url: Optional[str] = None
    link_caption: Optional[str] = None
    link_description: Optional[str] = None
    page_id: Optional[str] = None


class CreativeResponse(BaseModel):
    """Schema for creative response."""
    id: int
    meta_creative_id: Optional[str]
    name: str
    title: Optional[str]
    body: Optional[str]
    call_to_action_type: Optional[str]
    image_url: Optional[str]
    image_hash: Optional[str]
    link_url: Optional[str]
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


class PerformanceResponse(BaseModel):
    """Schema for performance metrics response."""
    id: int
    entity_type: str
    entity_id: int
    date: datetime
    impressions: int
    reach: int
    clicks: int
    ctr: float
    spend: float
    cpc: float
    cpm: float
    cpa: float
    conversions: int
    
    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    """Generic message response."""
    message: str
    success: bool = True
    data: Optional[Any] = None
