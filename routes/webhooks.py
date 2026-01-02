from fastapi import APIRouter, Request, HTTPException, Query
from config import get_settings
from loguru import logger
import hashlib
import hmac

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])

settings = get_settings()


@router.get("/meta")
async def verify_webhook(
    hub_mode: str = Query(alias="hub.mode"),
    hub_verify_token: str = Query(alias="hub.verify_token"),
    hub_challenge: str = Query(alias="hub.challenge")
):
    """
    Webhook verification endpoint for Meta.
    Meta will call this endpoint to verify the webhook URL.
    """
    if hub_mode == "subscribe" and hub_verify_token == settings.webhook_verify_token:
        logger.info("Webhook verified successfully")
        return int(hub_challenge)
    else:
        logger.warning("Webhook verification failed")
        raise HTTPException(status_code=403, detail="Verification failed")


@router.post("/meta")
async def receive_webhook(request: Request):
    """
    Receive webhook events from Meta.
    This endpoint receives real-time updates about ad performance, delivery, etc.
    """
    try:
        # Verify signature
        signature = request.headers.get("X-Hub-Signature-256", "")
        body = await request.body()
        
        expected_signature = "sha256=" + hmac.new(
            settings.webhook_secret.encode(),
            body,
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(signature, expected_signature):
            logger.warning("Invalid webhook signature")
            raise HTTPException(status_code=403, detail="Invalid signature")
        
        # Parse webhook data
        data = await request.json()
        
        logger.info(f"Received webhook: {data}")
        
        # Process webhook events
        if "entry" in data:
            for entry in data["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        field = change.get("field")
                        value = change.get("value")
                        
                        logger.info(f"Webhook change - Field: {field}, Value: {value}")
                        
                        # Handle different webhook types
                        if field == "adaccount":
                            # Handle ad account changes
                            await handle_adaccount_change(value)
                        elif field == "campaign":
                            # Handle campaign changes
                            await handle_campaign_change(value)
                        # Add more handlers as needed
        
        return {"status": "ok"}
        
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


async def handle_adaccount_change(value: dict):
    """Handle ad account webhook changes."""
    logger.info(f"Processing ad account change: {value}")
    # Implement your logic here
    # For example: sync performance data, update campaign status, etc.


async def handle_campaign_change(value: dict):
    """Handle campaign webhook changes."""
    logger.info(f"Processing campaign change: {value}")
    # Implement your logic here
