from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from services import CampaignService, MonitoringService
from schemas import CampaignCreate, CampaignUpdate, CampaignResponse, MessageResponse, PerformanceResponse
from typing import List
from loguru import logger

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


@router.post("/", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def create_campaign(campaign_data: CampaignCreate, db: Session = Depends(get_db)):
    """Create a new campaign (draft)."""
    try:
        service = CampaignService(db)
        campaign = service.create_campaign(campaign_data.model_dump())
        return campaign
    except Exception as e:
        logger.error(f"Error creating campaign: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{campaign_id}/publish", response_model=CampaignResponse)
async def publish_campaign(campaign_id: int, db: Session = Depends(get_db)):
    """Publish campaign to Meta."""
    try:
        service = CampaignService(db)
        campaign = service.publish_campaign(campaign_id)
        return campaign
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error publishing campaign: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[CampaignResponse])
async def list_campaigns(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all campaigns."""
    try:
        service = CampaignService(db)
        campaigns = service.list_campaigns(skip=skip, limit=limit)
        return campaigns
    except Exception as e:
        logger.error(f"Error listing campaigns: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(campaign_id: int, db: Session = Depends(get_db)):
    """Get campaign by ID."""
    try:
        service = CampaignService(db)
        campaign = service.get_campaign(campaign_id)
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
        return campaign
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting campaign: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(campaign_id: int, update_data: CampaignUpdate, db: Session = Depends(get_db)):
    """Update campaign."""
    try:
        service = CampaignService(db)
        campaign = service.update_campaign(campaign_id, update_data.model_dump(exclude_unset=True))
        return campaign
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating campaign: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{campaign_id}", response_model=MessageResponse)
async def delete_campaign(campaign_id: int, db: Session = Depends(get_db)):
    """Delete campaign."""
    try:
        service = CampaignService(db)
        service.delete_campaign(campaign_id)
        return MessageResponse(message="Campaign deleted successfully")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error deleting campaign: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{campaign_id}/sync", response_model=CampaignResponse)
async def sync_campaign(campaign_id: int, db: Session = Depends(get_db)):
    """Sync campaign data from Meta."""
    try:
        service = CampaignService(db)
        campaign = service.sync_campaign_from_meta(campaign_id)
        return campaign
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error syncing campaign: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{campaign_id}/performance", response_model=List[PerformanceResponse])
async def get_campaign_performance(campaign_id: int, days: int = 7, db: Session = Depends(get_db)):
    """Get campaign performance metrics."""
    try:
        service = MonitoringService(db)
        performance = service.get_performance_history("CAMPAIGN", campaign_id, days)
        return performance
    except Exception as e:
        logger.error(f"Error getting performance: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{campaign_id}/sync-performance", response_model=PerformanceResponse)
async def sync_campaign_performance(campaign_id: int, db: Session = Depends(get_db)):
    """Sync campaign performance from Meta."""
    try:
        # Get campaign to get meta_campaign_id
        campaign_service = CampaignService(db)
        campaign = campaign_service.get_campaign(campaign_id)
        
        if not campaign or not campaign.meta_campaign_id:
            raise HTTPException(status_code=404, detail="Campaign not found or not published")
        
        monitoring_service = MonitoringService(db)
        performance = monitoring_service.sync_performance_metrics(
            campaign.meta_campaign_id,
            "CAMPAIGN",
            campaign_id
        )
        
        return performance
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error syncing performance: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
