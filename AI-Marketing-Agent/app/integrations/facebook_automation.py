"""Browser automation for Facebook Ads Manager using Playwright."""

from playwright.async_api import async_playwright, Page, Browser
from typing import Dict, Optional
from loguru import logger
from app.core.config import get_settings
import asyncio

settings = get_settings()


class FacebookAdsAutomation:
    """Automates Facebook Ads Manager UI interactions using Playwright."""
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.playwright = None
    
    async def initialize(self):
        """Initialize browser and navigate to Facebook Ads Manager."""
        try:
            self.playwright = await async_playwright().start()
            
            # Launch browser (headless=False to see what's happening)
            self.browser = await self.playwright.chromium.launch(
                headless=False,  # Set to True for production
                args=['--start-maximized']
            )
            
            # Create context with viewport
            context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080}
            )
            
            self.page = await context.new_page()
            
            logger.info("Browser initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing browser: {str(e)}")
            raise
    
    async def login_to_facebook(self, email: str, password: str):
        """
        Login to Facebook (if not already logged in).
        
        Args:
            email: Facebook email
            password: Facebook password
        """
        try:
            await self.page.goto('https://www.facebook.com/login')
            await self.page.wait_for_load_state('networkidle')
            
            # Fill login form
            await self.page.fill('input[name="email"]', email)
            await self.page.fill('input[name="pass"]', password)
            
            # Click login button
            await self.page.click('button[name="login"]')
            await self.page.wait_for_load_state('networkidle')
            
            logger.info("Logged in to Facebook")
            
        except Exception as e:
            logger.error(f"Error logging in: {str(e)}")
            raise
    
    async def navigate_to_ads_manager(self, ad_account_id: str):
        """Navigate to Facebook Ads Manager."""
        try:
            url = f"https://adsmanager.facebook.com/adsmanager/manage/campaigns?act={ad_account_id}"
            await self.page.goto(url)
            await self.page.wait_for_load_state('networkidle')
            await asyncio.sleep(2)  # Wait for dynamic content
            
            logger.info("Navigated to Ads Manager")
            
        except Exception as e:
            logger.error(f"Error navigating to Ads Manager: {str(e)}")
            raise
    
    async def create_campaign_ui(self, campaign_data: Dict) -> Dict:
        """
        Create a campaign through the Facebook Ads Manager UI.
        
        Args:
            campaign_data: Dictionary with campaign details
                - name: Campaign name
                - objective: Campaign objective
                - budget: Daily budget
                - ad_copy: Ad copy text
                - website_url: Destination URL
                
        Returns:
            Dictionary with campaign creation result
        """
        try:
            logger.info("Starting campaign creation through UI")
            
            # Step 1: Click Create button
            await self._click_create_button()
            
            # Step 2: Select campaign objective
            await self._select_objective(campaign_data.get('objective', 'Traffic'))
            
            # Step 3: Set campaign name
            await self._set_campaign_name(campaign_data['name'])
            
            # Step 4: Continue to ad set
            await self._continue_to_ad_set()
            
            # Step 5: Set targeting
            await self._set_targeting(campaign_data.get('targeting', {}))
            
            # Step 6: Set budget
            await self._set_budget(campaign_data.get('budget', 50))
            
            # Step 7: Continue to ad creation
            await self._continue_to_ad()
            
            # Step 8: Create ad creative
            await self._create_ad_creative(
                ad_copy=campaign_data.get('ad_copy', ''),
                website_url=campaign_data['website_url']
            )
            
            # Step 9: Publish campaign
            result = await self._publish_campaign()
            
            logger.info("Campaign created successfully through UI")
            
            return {
                'success': True,
                'message': 'Campaign created successfully',
                'campaign_name': campaign_data['name']
            }
            
        except Exception as e:
            logger.error(f"Error creating campaign through UI: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def _click_create_button(self):
        """Click the Create button in Ads Manager."""
        try:
            # Wait for and click the Create button
            create_button = await self.page.wait_for_selector('button:has-text("Create")', timeout=10000)
            await create_button.click()
            await asyncio.sleep(2)
            
            logger.info("Clicked Create button")
            
        except Exception as e:
            logger.error(f"Error clicking Create button: {str(e)}")
            raise
    
    async def _select_objective(self, objective: str):
        """Select campaign objective."""
        try:
            # Map objective names to UI text
            objective_map = {
                'Traffic': 'Traffic',
                'Awareness': 'Awareness',
                'Engagement': 'Engagement',
                'Leads': 'Leads',
                'Sales': 'Sales'
            }
            
            objective_text = objective_map.get(objective, 'Traffic')
            
            # Click on the objective
            await self.page.click(f'text={objective_text}')
            await asyncio.sleep(1)
            
            # Click Continue
            await self.page.click('button:has-text("Continue")')
            await asyncio.sleep(2)
            
            logger.info(f"Selected objective: {objective_text}")
            
        except Exception as e:
            logger.error(f"Error selecting objective: {str(e)}")
            raise
    
    async def _set_campaign_name(self, name: str):
        """Set campaign name."""
        try:
            # Find campaign name input
            name_input = await self.page.wait_for_selector('input[placeholder*="Campaign name"]', timeout=5000)
            await name_input.fill(name)
            await asyncio.sleep(1)
            
            logger.info(f"Set campaign name: {name}")
            
        except Exception as e:
            logger.warning(f"Could not set campaign name: {str(e)}")
    
    async def _continue_to_ad_set(self):
        """Continue to ad set creation."""
        try:
            await self.page.click('button:has-text("Next")')
            await asyncio.sleep(2)
            
            logger.info("Continued to ad set")
            
        except Exception as e:
            logger.error(f"Error continuing to ad set: {str(e)}")
            raise
    
    async def _set_targeting(self, targeting: Dict):
        """Set ad set targeting."""
        try:
            # Set location (simplified - in production, handle more complex targeting)
            location = targeting.get('location', 'United States')
            
            # Click location field
            await self.page.click('input[placeholder*="Location"]')
            await asyncio.sleep(1)
            
            # Type location
            await self.page.keyboard.type(location)
            await asyncio.sleep(1)
            
            # Select first result
            await self.page.keyboard.press('Enter')
            await asyncio.sleep(1)
            
            logger.info(f"Set targeting location: {location}")
            
        except Exception as e:
            logger.warning(f"Could not set targeting: {str(e)}")
    
    async def _set_budget(self, budget: float):
        """Set daily budget."""
        try:
            # Find budget input
            budget_input = await self.page.wait_for_selector('input[placeholder*="Budget"]', timeout=5000)
            await budget_input.fill(str(budget))
            await asyncio.sleep(1)
            
            logger.info(f"Set budget: ${budget}")
            
        except Exception as e:
            logger.warning(f"Could not set budget: {str(e)}")
    
    async def _continue_to_ad(self):
        """Continue to ad creation."""
        try:
            await self.page.click('button:has-text("Next")')
            await asyncio.sleep(2)
            
            logger.info("Continued to ad creation")
            
        except Exception as e:
            logger.error(f"Error continuing to ad: {str(e)}")
            raise
    
    async def _create_ad_creative(self, ad_copy: str, website_url: str):
        """Create ad creative."""
        try:
            # Set primary text
            text_input = await self.page.wait_for_selector('textarea[placeholder*="Primary text"]', timeout=5000)
            await text_input.fill(ad_copy)
            await asyncio.sleep(1)
            
            # Set website URL
            url_input = await self.page.wait_for_selector('input[placeholder*="Website URL"]', timeout=5000)
            await url_input.fill(website_url)
            await asyncio.sleep(1)
            
            logger.info("Created ad creative")
            
        except Exception as e:
            logger.warning(f"Could not create ad creative: {str(e)}")
    
    async def _publish_campaign(self) -> Dict:
        """Publish the campaign."""
        try:
            # Click Publish button
            await self.page.click('button:has-text("Publish")')
            await asyncio.sleep(3)
            
            logger.info("Campaign published")
            
            return {'success': True}
            
        except Exception as e:
            logger.error(f"Error publishing campaign: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    async def close(self):
        """Close browser."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        
        logger.info("Browser closed")
