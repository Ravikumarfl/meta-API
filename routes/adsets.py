from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from services import AdSetService, CampaignService
from schemas import AdSetCreate, AdSetResponse, MessageResponse
from typing import List, Optional
from loguru import logger

router = APIRouter(prefix="/api/adsets", tags=["adsets"])


@router.post("/", response_model=AdSetResponse, status_code=status.HTTP_201_CREATED)
async def create_adset(adset_data: AdSetCreate, db: Session = Depends(get_db)):
    """Create a new ad set (draft)."""
    try:
        service = AdSetService(db)
        adset = service.create_adset(adset_data.model_dump())
        return adset
    except Exception as e:
        logger.error(f"Error creating ad set: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{adset_id}/publish", response_model=AdSetResponse)
async def publish_adset(adset_id: int, db: Session = Depends(get_db)):
    """Publish ad set to Meta."""
    try:
        adset_service = AdSetService(db)
        adset = adset_service.get_adset(adset_id)
        
        if not adset:
            raise HTTPException(status_code=404, detail="Ad set not found")
        
        # Get campaign to get meta_campaign_id
        campaign_service = CampaignService(db)
        campaign = campaign_service.get_campaign(adset.campaign_id)
        
        if not campaign or not campaign.meta_campaign_id:
            raise HTTPException(status_code=400, detail="Campaign not published to Meta")
        
        adset = adset_service.publish_adset(adset_id, campaign.meta_campaign_id)
        return adset
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error publishing ad set: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[AdSetResponse])
async def list_adsets(campaign_id: Optional[int] = None, skip: int = 0, 
                      limit: int = 100, db: Session = Depends(get_db)):
    """List ad sets, optionally filtered by campaign."""
    try:
        service = AdSetService(db)
        adsets = service.list_adsets(campaign_id=campaign_id, skip=skip, limit=limit)
        return adsets
    except Exception as e:
        logger.error(f"Error listing ad sets: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{adset_id}", response_model=AdSetResponse)
async def get_adset(adset_id: int, db: Session = Depends(get_db)):
    """Get ad set by ID."""
    try:
        service = AdSetService(db)
        adset = service.get_adset(adset_id)
        if not adset:
            raise HTTPException(status_code=404, detail="Ad set not found")
        return adset
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting ad set: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{adset_id}", response_model=AdSetResponse)
async def update_adset(adset_id: int, update_data: dict, db: Session = Depends(get_db)):
    """Update ad set."""
    try:
        service = AdSetService(db)
        adset = service.update_adset(adset_id, update_data)
        return adset
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating ad set: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
