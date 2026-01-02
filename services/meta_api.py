from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign as FBCampaign
from facebook_business.adobjects.adset import AdSet as FBAdSet
from facebook_business.adobjects.ad import Ad as FBAd
from facebook_business.adobjects.adcreative import AdCreative
from facebook_business.adobjects.adimage import AdImage
from facebook_business.adobjects.advideo import AdVideo
from facebook_business.exceptions import FacebookRequestError
from config import get_settings
from loguru import logger
from typing import Dict, Any, Optional, List
import time


class MetaAPIService:
    """Service for interacting with Meta Marketing API."""
    
    def __init__(self):
        self.settings = get_settings()
        self._initialize_api()
        
    def _initialize_api(self):
        """Initialize Facebook Ads API."""
        try:
            FacebookAdsApi.init(
                app_id=self.settings.meta_app_id,
                app_secret=self.settings.meta_app_secret,
                access_token=self.settings.meta_access_token,
                api_version=self.settings.meta_api_version
            )
            self.ad_account = AdAccount(self.settings.meta_ad_account_id)
            logger.info(f"Meta API initialized successfully for account: {self.settings.meta_ad_account_id}")
        except Exception as e:
            logger.error(f"Failed to initialize Meta API: {str(e)}")
            raise
    
    def _handle_api_error(self, error: FacebookRequestError, operation: str) -> None:
        """Handle Meta API errors with logging."""
        error_data = error.api_error_message()
        logger.error(f"Meta API Error during {operation}: {error_data}")
        raise
    
    def _retry_on_rate_limit(self, func, *args, max_retries: int = 3, **kwargs):
        """Retry function on rate limit errors."""
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except FacebookRequestError as e:
                if e.api_error_code() == 17:  # Rate limit error
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.warning(f"Rate limit hit. Waiting {wait_time}s before retry {attempt + 1}/{max_retries}")
                    time.sleep(wait_time)
                    if attempt == max_retries - 1:
                        raise
                else:
                    raise
    
    def create_campaign(self, campaign_data: Dict[str, Any]) -> str:
        """
        Create a new campaign in Meta.
        
        Args:
            campaign_data: Dictionary containing campaign parameters
            
        Returns:
            Meta campaign ID
        """
        try:
            params = {
                'name': campaign_data['name'],
                'objective': campaign_data['objective'],
                'status': campaign_data.get('status', 'PAUSED'),
                'special_ad_categories': campaign_data.get('special_ad_categories', []),
            }
            
            # Add budget sharing parameter if provided (required when not using campaign budget)
            if 'is_adset_budget_sharing_enabled' in campaign_data:
                params['is_adset_budget_sharing_enabled'] = campaign_data['is_adset_budget_sharing_enabled']
            
            if 'daily_budget' in campaign_data:
                params['daily_budget'] = int(campaign_data['daily_budget'] * 100)  # Convert to cents
            elif 'lifetime_budget' in campaign_data:
                params['lifetime_budget'] = int(campaign_data['lifetime_budget'] * 100)
            
            campaign = self._retry_on_rate_limit(
                self.ad_account.create_campaign,
                params=params
            )
            
            campaign_id = campaign['id']
            logger.info(f"Campaign created successfully: {campaign_id}")
            return campaign_id
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "create_campaign")
    
    def update_campaign(self, campaign_id: str, update_data: Dict[str, Any]) -> bool:
        """Update an existing campaign."""
        try:
            campaign = FBCampaign(campaign_id)
            
            params = {}
            if 'name' in update_data:
                params['name'] = update_data['name']
            if 'status' in update_data:
                params['status'] = update_data['status']
            if 'daily_budget' in update_data:
                params['daily_budget'] = int(update_data['daily_budget'] * 100)
            
            self._retry_on_rate_limit(campaign.api_update, params=params)
            logger.info(f"Campaign updated successfully: {campaign_id}")
            return True
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "update_campaign")
    
    def get_campaign(self, campaign_id: str) -> Dict[str, Any]:
        """Get campaign details from Meta."""
        try:
            campaign = FBCampaign(campaign_id)
            fields = [
                'name', 'objective', 'status', 'daily_budget', 
                'lifetime_budget', 'created_time', 'updated_time'
            ]
            
            data = self._retry_on_rate_limit(campaign.api_get, fields=fields)
            return data.export_all_data()
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "get_campaign")
    
    def delete_campaign(self, campaign_id: str) -> bool:
        """Delete (archive) a campaign."""
        try:
            campaign = FBCampaign(campaign_id)
            self._retry_on_rate_limit(campaign.api_update, params={'status': 'DELETED'})
            logger.info(f"Campaign deleted: {campaign_id}")
            return True
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "delete_campaign")
    
    def create_adset(self, adset_data: Dict[str, Any]) -> str:
        """Create a new ad set."""
        try:
            params = {
                'name': adset_data['name'],
                'campaign_id': adset_data['campaign_id'],
                'status': adset_data.get('status', 'PAUSED'),
                'billing_event': adset_data.get('billing_event', 'IMPRESSIONS'),
                'targeting': adset_data.get('targeting', {}),
            }
            
            # Add bid_strategy if provided (required for some objectives)
            if 'bid_strategy' in adset_data:
                params['bid_strategy'] = adset_data['bid_strategy']
            
            # Add optimization_goal if provided
            if 'optimization_goal' in adset_data:
                params['optimization_goal'] = adset_data['optimization_goal']
            
            if 'daily_budget' in adset_data:
                params['daily_budget'] = int(adset_data['daily_budget'] * 100)
            elif 'lifetime_budget' in adset_data:
                params['lifetime_budget'] = int(adset_data['lifetime_budget'] * 100)
            
            if 'start_time' in adset_data:
                params['start_time'] = adset_data['start_time']
            if 'end_time' in adset_data:
                params['end_time'] = adset_data['end_time']
            
            if 'bid_amount' in adset_data:
                params['bid_amount'] = int(adset_data['bid_amount'] * 100)
            
            adset = self._retry_on_rate_limit(
                self.ad_account.create_ad_set,
                params=params
            )
            
            adset_id = adset['id']
            logger.info(f"Ad set created successfully: {adset_id}")
            return adset_id
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "create_adset")
    
    def upload_image(self, image_path: str) -> Dict[str, str]:
        """Upload an image to Meta."""
        try:
            image = AdImage(parent_id=self.settings.meta_ad_account_id)
            image[AdImage.Field.filename] = image_path
            
            image = self._retry_on_rate_limit(image.remote_create)
            
            result = {
                'hash': image[AdImage.Field.hash],
                'url': image.get(AdImage.Field.url, '')
            }
            logger.info(f"Image uploaded successfully: {result['hash']}")
            return result
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "upload_image")
    
    def upload_video(self, video_path: str) -> Dict[str, str]:
        """Upload a video to Meta."""
        try:
            video = AdVideo(parent_id=self.settings.meta_ad_account_id)
            video[AdVideo.Field.filepath] = video_path
            
            # AdVideo.remote_create handles chunked upload automatically
            video = self._retry_on_rate_limit(video.remote_create)
            
            result = {
                'id': video['id'],
                # Videos might not have a URL immediately available like images
                'filepath': video_path 
            }
            logger.info(f"Video uploaded successfully: {result['id']}")
            return result
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "upload_video")

    def create_creative(self, creative_data: Dict[str, Any]) -> str:
        """Create an ad creative (Image or Video)."""
        try:
            object_story_spec = {
                'page_id': creative_data.get('page_id'),
            }
            
            # Handle Video Creative
            if 'video_id' in creative_data:
                object_story_spec['video_data'] = {
                    'video_id': creative_data['video_id'],
                    'message': creative_data.get('body', ''),
                    'title': creative_data.get('title', ''),
                    'call_to_action': {
                        'type': creative_data.get('call_to_action_type', 'LEARN_MORE'),
                        'value': {'link': creative_data.get('link_url', '')}
                    }
                }
                if 'image_url' in creative_data:
                    object_story_spec['video_data']['image_url'] = creative_data['image_url']
            
            # Handle Image Creative (Link Data)
            else:
                object_story_spec['link_data'] = {
                    'message': creative_data.get('body', ''),
                    'link': creative_data.get('link_url', ''),
                    'name': creative_data.get('title', ''),
                    'description': creative_data.get('link_description', ''),
                    'call_to_action': {
                        'type': creative_data.get('call_to_action_type', 'LEARN_MORE')
                    }
                }
                if 'image_hash' in creative_data:
                    object_story_spec['link_data']['image_hash'] = creative_data['image_hash']
            
            params = {
                'name': creative_data['name'],
                'object_story_spec': object_story_spec
            }
            
            creative = AdCreative(parent_id=self.settings.meta_ad_account_id)
            creative = self._retry_on_rate_limit(
                creative.remote_create,
                params=params
            )
            
            creative_id = creative['id']
            logger.info(f"Creative created successfully: {creative_id}")
            return creative_id
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "create_creative")
    
    def create_ad(self, ad_data: Dict[str, Any]) -> str:
        """Create an ad."""
        try:
            params = {
                'name': ad_data['name'],
                'adset_id': ad_data['adset_id'],
                'creative': {'creative_id': ad_data['creative_id']},
                'status': ad_data.get('status', 'PAUSED')
            }
            
            ad = self._retry_on_rate_limit(
                self.ad_account.create_ad,
                params=params
            )
            
            ad_id = ad['id']
            logger.info(f"Ad created successfully: {ad_id}")
            return ad_id
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "create_ad")
    
    def get_insights(self, entity_id: str, entity_type: str = 'campaign', 
                     date_preset: str = 'today') -> Dict[str, Any]:
        """
        Get performance insights for a campaign, ad set, or ad.
        
        Args:
            entity_id: Meta ID of the entity
            entity_type: Type of entity ('campaign', 'adset', 'ad')
            date_preset: Date range preset (today, yesterday, last_7d, etc.)
        """
        try:
            entity_map = {
                'campaign': FBCampaign,
                'adset': FBAdSet,
                'ad': FBAd
            }
            
            entity_class = entity_map.get(entity_type.lower())
            if not entity_class:
                raise ValueError(f"Invalid entity type: {entity_type}")
            
            entity = entity_class(entity_id)
            
            fields = [
                'impressions', 'reach', 'frequency', 'clicks', 'ctr',
                'unique_clicks', 'spend', 'cpc', 'cpm', 'cpp',
                'conversions', 'cost_per_conversion'
            ]
            
            params = {
                'date_preset': date_preset,
                'level': entity_type.lower()
            }
            
            insights = self._retry_on_rate_limit(
                entity.get_insights,
                fields=fields,
                params=params
            )
            
            if insights:
                return insights[0].export_all_data()
            return {}
            
        except FacebookRequestError as e:
            self._handle_api_error(e, "get_insights")


# Singleton instance
_meta_api_service = None

def get_meta_api_service() -> MetaAPIService:
    """Get singleton instance of MetaAPIService."""
    global _meta_api_service
    if _meta_api_service is None:
        _meta_api_service = MetaAPIService()
    return _meta_api_service
