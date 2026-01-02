"""
Main ad creation service that orchestrates the entire ad creation workflow.
"""
from services.crew_agents import AdCreationCrew
from services.image_generator import ImageGenerator
from services.meta_api import MetaAPIService
from sqlalchemy.orm import Session
from loguru import logger
from typing import Dict, Any
import re
import os


class AdCreatorService:
    """Orchestrates automated ad creation using CrewAI and Meta API."""
    
    def __init__(self, db: Session):
        self.db = db
        self.crew = AdCreationCrew()
        self.image_gen = ImageGenerator()
        self.meta_api = MetaAPIService()
    
    def extract_url_from_message(self, message: str) -> str:
        """Extract URL from user message."""
        # Look for URLs in the message
        url_pattern = r'https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&/=]*)'
        urls = re.findall(url_pattern, message)
        
        if urls:
            return urls[0]
        
        # Look for domain names without http
        domain_pattern = r'(?:www\.)?([a-zA-Z0-9-]+\.(?:com|net|org|io|co|ai|app))'
        domains = re.findall(domain_pattern, message)
        
        if domains:
            return f"https://{domains[0]}"
            
        # Look for "create ad for [BRAND]" pattern or just single word inputs
        # Matches: "create ad for nike", "create a ad for nike", "create ads for nike"
        brand_pattern = r'create (?:an? )?ads? for ([a-zA-Z0-9]+)'
        brand_match = re.search(brand_pattern, message.lower())
        
        if brand_match:
            brand = brand_match.group(1)
            return f"https://{brand}.com"
        
        # Check for simple "create ad" with no arguments -> Default to Vibrant Life
        if "create ad" in message.lower() or "create campaign" in message.lower():
            return "https://vibrantlifespa.com"
            
        return None
    
    def parse_ai_content(self, ad_copy: str) -> Dict[str, str]:
        """
        Parse AI-generated content format:
        Campaign: [name]
        Headline: [headline]
        Text: [text]
        CTA: [cta]
        
        Returns:
            Dictionary with campaign_name, headline, primary_text, call_to_action
        """
        try:
            # Use regex to robustly capture multi-line content for each section
            # Pattern matches "Key: Value" until the next Key or End of String
            pattern = r'(Campaign|Headline|Text|CTA):\s*(.*?)(?=\n(?:Campaign|Headline|Text|CTA):|\Z)'
            matches = re.findall(pattern, ad_copy, re.DOTALL | re.IGNORECASE)
            
            parsed = {}
            for key, value in matches:
                key = key.lower()
                value = value.strip()
                
                if key == 'campaign':
                    parsed['campaign_name'] = value
                elif key == 'headline':
                    parsed['headline'] = value[:40]  # Meta limit
                elif key == 'text':
                    parsed['primary_text'] = value[:1000] # Truncate if too long, but capture full block
                elif key == 'cta':
                    parsed['call_to_action'] = value

            # Process CTA mapping
            cta_input = parsed.get('call_to_action', '')
            cta_map = {
                'shop now': 'SHOP_NOW',
                'learn more': 'LEARN_MORE',
                'sign up': 'SIGN_UP',
                'download': 'DOWNLOAD',
                'get offer': 'GET_OFFER',
                'get quote': 'GET_QUOTE',
                'contact us': 'CONTACT_US',
                'apply now': 'APPLY_NOW',
                'book now': 'BOOK_NOW',
                'book appointment': 'BOOK_NOW',
                'see more': 'SEE_MORE'
            }
            # Default to BOOK_NOW per user request ("everytime it need book Appointment")
            parsed['call_to_action'] = cta_map.get(cta_input.lower(), 'BOOK_NOW')
            
            # Fallback values if parsing fails
            if 'campaign_name' not in parsed:
                parsed['campaign_name'] = 'AI Generated Campaign'
            if 'headline' not in parsed:
                parsed['headline'] = 'Discover Amazing Products'
            if 'primary_text' not in parsed:
                parsed['primary_text'] = 'Check out our latest offerings!'
            if 'call_to_action' not in parsed:
                parsed['call_to_action'] = 'BOOK_NOW'
            
            logger.info(f"Parsed AI content: {parsed}")
            return parsed
            
        except Exception as e:
            logger.error(f"Error parsing AI content: {str(e)}")
            return {
                'campaign_name': 'AI Generated Campaign',
                'headline': 'Discover Amazing Products',
                'primary_text': 'Check out our latest offerings!',
                'call_to_action': 'LEARN_MORE'
            }
    
    async def create_ad_from_website(self, website_url: str) -> Dict[str, Any]:
        """
        Create a complete Meta ad campaign from a website URL.
        
        Args:
            website_url: URL of the website to create ads for
            
        Returns:
            Dictionary with campaign creation results
        """
        try:
            logger.info(f"Starting ad creation for: {website_url}")
            
            # Step 1: Use CrewAI to analyze and generate content
            logger.info("Running CrewAI agents...")
            
            # Detect style based on URL or keywords
            style = "default"
            if any(k in website_url.lower() for k in ['spa', 'clinic', 'medical', 'skin', 'beauty', 'vibrant']):
                style = "med_spa_educational"
            
            campaign_data = await self.crew.create_ad_campaign(website_url, style=style)
            
            # Step 2: Generate ad image
            logger.info("Generating ad image...")
            website_name = campaign_data.get('website_title', 'Business')
            image_prompt = campaign_data.get('image_prompt', 'Professional business image')
            
            # Pass campaign data to image generator for personalized ads
            image_bytes, image_format = await self.image_gen.generate_ad_image(
                image_prompt,
                website_name,
                campaign_data=campaign_data  # Pass full campaign data
            )
            
            # Save base AI image temporarily
            # Sanitize website name for filename (remove http, special chars)
            safe_name = re.sub(r'[^a-zA-Z0-9]', '_', website_name)[:50]
            base_image_path = self.image_gen.save_image_to_file(
                image_bytes,
                f"base_bg_{safe_name}.png"
            )
            
            # Step 3: Parse AI-generated content (moved up to use in HTML gen)
            logger.info("Parsing AI-generated ad content...")
            ad_copy = campaign_data.get('ad_copy', '')
            parsed_content = self.parse_ai_content(ad_copy)
            
            # --- HTML AD GENERATION INTEGRATION ---
            final_image_path = base_image_path # Default to base image if HTML gen fails
            try:
                logger.info("Generating High-Quality HTML Ad Visual...")
                from services.dom_capture_service import DomCaptureService
                dom_service = DomCaptureService()
                
                html_data = {
                    'headline': parsed_content['headline'],
                    'primary_text': parsed_content['primary_text'],
                    'cta': "Book Appointment" if parsed_content['call_to_action'] == 'BOOK_NOW' else parsed_content['call_to_action'].replace('_', ' ').title(),
                    # Default: use the AI generated base image as background
                    'bg_image_url': f"file://{base_image_path}"
                }

                # OVERRIDE: Use high-quality medical stock photo for Vibrant Life / Med Spa ads
                if style == "med_spa_educational":
                    # Curated list of high-quality Medical/Spa/Science backgrounds
                    import random
                    bg_options = [
                        "https://images.unsplash.com/photo-1579684385127-1ef15d508118?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80", # Medical Abstract (Blue/Purple)
                        "https://images.unsplash.com/photo-1666214280557-f1b5022eb634?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80", # DNA/Science Abstract
                        "https://images.unsplash.com/photo-1532938911079-1b06ac7ceec7?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80", # Doctor Desk/Stethoscope
                        "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80", # Hospital/Clean Blur
                        "https://images.unsplash.com/photo-1516549655169-df83fc2f9394?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80", # Laboratory Glassware
                        "https://images.unsplash.com/photo-1629904853075-7262979698bd?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80", # Spa/Aesthetic Facial
                        "https://images.unsplash.com/photo-1584132967494-61c69606675e?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80"  # Medical Equipment Close-up
                    ]
                    selected_bg = random.choice(bg_options)
                    logger.info(f"Selected random background image: {selected_bg}")
                    html_data['bg_image_url'] = selected_bg
                
                # Generate HTML with Content
                html_content = dom_service.generate_html_ad(html_data)

                
                # Capture Image
                # Use simple UUID for filename to avoid any characteristic issues
                import uuid
                html_filename = f"ad_{uuid.uuid4().hex[:12]}.png"
                captured_path = dom_service.capture_ad_image(html_content, html_filename)
                
                if captured_path and os.path.exists(captured_path):
                    final_image_path = captured_path
                    logger.info(f"Successfully generated HTML-based ad image: {final_image_path}")
                else:
                    logger.warning("HTML capture returned None, using base AI image.")
                    
            except Exception as e:
                logger.error(f"HTML Ad Generation failed: {e}. Falling back to base AI image.")
            # ----------------------------------------
            
            # Step 4: Create Meta campaign with AI-generated name
            logger.info("Creating Meta campaign...")
            campaign_name = parsed_content['campaign_name']
            
            # Create campaign via Meta API (no budget - set at ad set level)
            campaign_id = self.meta_api.create_campaign({
                'name': campaign_name,
                'objective': 'OUTCOME_TRAFFIC',
                'status': 'ACTIVE',
                'special_ad_categories': [],
                'is_adset_budget_sharing_enabled': False
            })
            
            # Step 5: Create ad set with 18+ targeting
            logger.info("Creating ad set with targeting...")
            adset_id = self.meta_api.create_adset({
                'name': f"{campaign_name} - Ad Set",
                'campaign_id': campaign_id,
                'daily_budget': 10,  # $10.00
                'billing_event': 'IMPRESSIONS',
                'optimization_goal': 'LINK_CLICKS',
                'bid_amount': 2.00,
                'targeting': {
                    'age_min': 18,
                    'age_max': 65,
                    'geo_locations': {
                        'countries': ['US', 'CA', 'GB', 'AU', 'IN']
                    }
                },
                'status': 'ACTIVE'
            })
            
            # Step 6: Upload image to Meta
            logger.info(f"Uploading final ad image to Meta: {final_image_path}")
            image_upload_result = self.meta_api.upload_image(final_image_path)
            image_hash = image_upload_result['hash']
            
            # Step 7: Create ad creative with AI-generated content
            creative_id = None
            ad_id = None
            try:
                logger.info("Creating ad creative with AI content...")
                
                creative_id = self.meta_api.create_creative({
                    'name': f"{campaign_name} - Creative",
                    'page_id': self.meta_api.settings.meta_page_id,
                    'body': parsed_content['primary_text'],
                    'link_url': website_url,
                    'title': parsed_content['headline'],
                    'link_description': f"Visit {website_name}",
                    'call_to_action_type': parsed_content['call_to_action'],
                    'image_hash': image_hash
                })
                
                # Step 8: Create ad (only if creative succeeded)
                logger.info("Creating ad...")
                ad_id = self.meta_api.create_ad({
                    'name': f"{campaign_name} - Ad",
                    'adset_id': adset_id,
                    'creative_id': creative_id,
                    'status': 'ACTIVE'
                })
                
                status_msg = 'ACTIVE - Ad is live and running'
                
            except Exception as e:
                logger.warning(f"Could not create creative/ad (likely Dev Mode): {str(e)}")
                # If these fail, we still consider the campaign/adset creation a success for testing
                status_msg = f'PARTIAL SUCCESS - Campaign/AdSet created. Ad Creative failed: {str(e)[:100]}...'
            
            result = {
                'success': True,
                'campaign_id': campaign_id,
                'adset_id': adset_id,
                'creative_id': creative_id,
                'ad_id': ad_id,
                'campaign_name': campaign_name,
                'website_url': website_url,
                'headline': parsed_content['headline'],
                'primary_text': parsed_content['primary_text'],
                'call_to_action': parsed_content['call_to_action'],
                'image_path': final_image_path,
                'targeting': '18-65 years old, US/CA/GB/AU/IN',
                'budget': '$10/day',
                'status': status_msg,
                'crew_data': campaign_data
            }
            
            logger.info(f"Successfully created complete ad campaign: {campaign_name}")
            logger.info(f"Campaign ID: {campaign_id}, Ad Set ID: {adset_id}, Ad ID: {ad_id}")
            
            # Send email notification
            try:
                from services.email_service import get_email_service
                email_service = get_email_service()
                email_service.send_ad_confirmation(
                    campaign_data=result,
                    image_path=final_image_path
                )
                logger.info("Email notification sent")
            except Exception as email_error:
                logger.error(f"Failed to send email notification: {str(email_error)}")
                # Don't fail the ad creation if email fails
            
            return result
            
        except Exception as e:
            logger.error(f"Error creating ad campaign: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'website_url': website_url
            }
