"""Facebook Marketing API client for autonomous campaign creation."""

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.ad import Ad
from facebook_business.adobjects.adcreative import AdCreative
from facebook_business.adobjects.adimage import AdImage
from typing import Dict, List, Optional
from loguru import logger
from app.core.config import get_settings

settings = get_settings()


class FacebookAdsClient:
    """Client for interacting with Facebook Marketing API."""
    
    def __init__(self):
        """Initialize Facebook Ads API client."""
        self.api = None
        self.ad_account = None
        self._initialize_api()
    
    def _initialize_api(self):
        """Initialize Facebook API with credentials."""
        try:
            # Initialize API
            FacebookAdsApi.init(
                app_id=settings.facebook_app_id,
                app_secret=settings.facebook_app_secret,
                access_token=settings.facebook_access_token
            )
            self.api = FacebookAdsApi.get_default_api()
            
            # Get ad account
            self.ad_account = AdAccount(f'act_{settings.facebook_ad_account_id}')
            
            logger.info("Facebook Ads API initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Facebook API: {str(e)}")
            raise
    
    def create_campaign(
        self,
        name: str,
        objective: str = 'OUTCOME_TRAFFIC',
        status: str = 'PAUSED'
    ) -> Dict:
        """
        Create a Facebook ad campaign.
        
        Args:
            name: Campaign name
            objective: Campaign objective (OUTCOME_TRAFFIC, OUTCOME_AWARENESS, etc.)
            status: Campaign status (ACTIVE or PAUSED)
            
        Returns:
            Dictionary with campaign details
        """
        try:
            campaign = Campaign(parent_id=self.ad_account.get_id_assured())
            campaign.update({
                Campaign.Field.name: name,
                Campaign.Field.objective: objective,
                Campaign.Field.status: status,
                Campaign.Field.special_ad_categories: []
            })
            campaign.remote_create()
            
            logger.info(f"Created campaign: {name} (ID: {campaign.get_id()})")
            
            return {
                'id': campaign.get_id(),
                'name': name,
                'objective': objective,
                'status': status
            }
        except Exception as e:
            logger.error(f"Error creating campaign: {str(e)}")
            raise
    
    def create_ad_set(
        self,
        campaign_id: str,
        name: str,
        daily_budget: int,
        targeting: Dict,
        optimization_goal: str = 'LINK_CLICKS',
        billing_event: str = 'IMPRESSIONS',
        bid_strategy: str = 'LOWEST_COST_WITHOUT_CAP'
    ) -> Dict:
        """
        Create an ad set within a campaign.
        
        Args:
            campaign_id: Parent campaign ID
            name: Ad set name
            daily_budget: Daily budget in cents
            targeting: Targeting specification
            optimization_goal: What to optimize for
            billing_event: What to bill for
            bid_strategy: Bidding strategy
            
        Returns:
            Dictionary with ad set details
        """
        try:
            import datetime
            
            # Set start time to now and end time to 7 days from now
            start_time = datetime.datetime.now()
            end_time = start_time + datetime.timedelta(days=7)
            
            ad_set = AdSet(parent_id=self.ad_account.get_id_assured())
            ad_set.update({
                AdSet.Field.name: name,
                AdSet.Field.campaign_id: campaign_id,
                AdSet.Field.daily_budget: daily_budget,
                AdSet.Field.billing_event: billing_event,
                AdSet.Field.optimization_goal: optimization_goal,
                AdSet.Field.bid_strategy: bid_strategy,
                AdSet.Field.targeting: targeting,
                AdSet.Field.start_time: start_time.isoformat(),
                AdSet.Field.end_time: end_time.isoformat(),
                AdSet.Field.status: 'PAUSED'
            })
            ad_set.remote_create()
            
            logger.info(f"Created ad set: {name} (ID: {ad_set.get_id()})")
            
            return {
                'id': ad_set.get_id(),
                'name': name,
                'daily_budget': daily_budget,
                'targeting': targeting
            }
        except Exception as e:
            logger.error(f"Error creating ad set: {str(e)}")
            raise
    
    def upload_image(self, image_url: str) -> str:
        """
        Upload an image to Facebook for use in ads.
        
        Args:
            image_url: URL of the image to upload
            
        Returns:
            Image hash
        """
        try:
            import requests
            from io import BytesIO
            
            # Download image
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
            image_data = BytesIO(response.content)
            
            # Upload to Facebook
            image = AdImage(parent_id=self.ad_account.get_id_assured())
            image[AdImage.Field.bytes] = image_data.getvalue()
            image.remote_create()
            
            image_hash = image[AdImage.Field.hash]
            logger.info(f"Uploaded image: {image_hash}")
            
            return image_hash
        except Exception as e:
            logger.error(f"Error uploading image: {str(e)}")
            return None
    
    def create_ad_creative(
        self,
        name: str,
        message: str,
        link: str,
        image_hash: Optional[str] = None,
        call_to_action_type: str = 'LEARN_MORE'
    ) -> Dict:
        """
        Create ad creative.
        
        Args:
            name: Creative name
            message: Ad copy/message
            link: Destination URL
            image_hash: Hash of uploaded image
            call_to_action_type: CTA button type
            
        Returns:
            Dictionary with creative details
        """
        try:
            creative = AdCreative(parent_id=self.ad_account.get_id_assured())
            
            object_story_spec = {
                'page_id': settings.facebook_page_id,
                'link_data': {
                    'message': message,
                    'link': link,
                    'call_to_action': {
                        'type': call_to_action_type,
                        'value': {
                            'link': link
                        }
                    }
                }
            }
            
            if image_hash:
                object_story_spec['link_data']['image_hash'] = image_hash
            
            creative.update({
                AdCreative.Field.name: name,
                AdCreative.Field.object_story_spec: object_story_spec
            })
            creative.remote_create()
            
            logger.info(f"Created ad creative: {name} (ID: {creative.get_id()})")
            
            return {
                'id': creative.get_id(),
                'name': name
            }
        except Exception as e:
            logger.error(f"Error creating ad creative: {str(e)}")
            raise
    
    def create_ad(
        self,
        ad_set_id: str,
        creative_id: str,
        name: str,
        status: str = 'PAUSED'
    ) -> Dict:
        """
        Create an ad.
        
        Args:
            ad_set_id: Parent ad set ID
            creative_id: Creative ID to use
            name: Ad name
            status: Ad status
            
        Returns:
            Dictionary with ad details
        """
        try:
            ad = Ad(parent_id=self.ad_account.get_id_assured())
            ad.update({
                Ad.Field.name: name,
                Ad.Field.adset_id: ad_set_id,
                Ad.Field.creative: {'creative_id': creative_id},
                Ad.Field.status: status
            })
            ad.remote_create()
            
            logger.info(f"Created ad: {name} (ID: {ad.get_id()})")
            
            return {
                'id': ad.get_id(),
                'name': name,
                'status': status
            }
        except Exception as e:
            logger.error(f"Error creating ad: {str(e)}")
            raise
    
    def get_targeting_spec(
        self,
        location: str,
        age_min: int = 25,
        age_max: int = 55,
        genders: List[int] = [0],  # 0 = all, 1 = male, 2 = female
        interests: List[str] = None
    ) -> Dict:
        """
        Generate targeting specification.
        
        Args:
            location: Location name (city, state, country)
            age_min: Minimum age
            age_max: Maximum age
            genders: Gender targeting
            interests: List of interest keywords
            
        Returns:
            Targeting specification dictionary
        """
        targeting = {
            'geo_locations': {
                'countries': ['US']
            },
            'age_min': age_min,
            'age_max': age_max,
            'genders': genders
        }
        
        # Add location if specified
        if 'TX' in location or 'Texas' in location:
            targeting['geo_locations']['regions'] = [{'key': '3875'}]  # Texas
        
        # Add interests if specified
        if interests:
            # Note: In production, you'd search for interest IDs
            # For now, using flexible_spec with interests
            targeting['flexible_spec'] = [
                {
                    'interests': [
                        {'name': interest} for interest in interests[:3]
                    ]
                }
            ]
        
        return targeting
