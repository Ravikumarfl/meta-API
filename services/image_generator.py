"""
Image generation service - PROFESSIONAL quality.
"""
from PIL import Image
import io
import base64
from loguru import logger
import re


class ImageGenerator:
    """Generate professional ad images."""
    
    def __init__(self):
        self.default_size = (1200, 628)
        
    async def generate_ad_image(self, prompt: str, website_name: str, campaign_data: dict = None) -> tuple[bytes, str]:
        """Generate PROFESSIONAL Nike-style ad."""
        try:
            from services.nike_style_ad_gen import get_professional_nike_generator
            
            nike_gen = get_professional_nike_generator()
            
            # Extract brand
            brand_name = website_name.split(':')[0].split('-')[0].strip()
            
            # Extract data
            headline = "DISCOVER AMAZING PRODUCTS"
            description = "Premium quality with exceptional value and service"
            
            if campaign_data:
                ad_copy = campaign_data.get('ad_copy', '')
                
                # Extract headline
                if 'Headline:' in ad_copy:
                    headline_line = [line for line in ad_copy.split('\n') if 'Headline:' in line]
                    if headline_line:
                        headline = headline_line[0].replace('Headline:', '').strip()
                
                # Extract description
                if 'Text:' in ad_copy:
                    text_line = [line for line in ad_copy.split('\n') if 'Text:' in line]
                    if text_line:
                        description = text_line[0].replace('Text:', '').strip()
            
            # Create PROFESSIONAL ad
            image = nike_gen.create_professional_ad(
                brand_name=brand_name,
                headline=headline,
                description=description
            )
            
            # Convert to bytes
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            logger.info(f"Generated PROFESSIONAL ad for: {website_name}")
            return img_byte_arr.getvalue(), "PNG"
            
        except Exception as e:
            logger.error(f"Error: {str(e)}")
            raise
    
    def save_image_to_file(self, image_bytes: bytes, filename: str) -> str:
        """Save image."""
        filepath = f"/tmp/{filename}"
        with open(filepath, 'wb') as f:
            f.write(image_bytes)
        logger.info(f"Saved: {filepath}")
        return filepath
    
    def image_to_base64(self, image_bytes: bytes) -> str:
        """Convert to base64."""
        return base64.b64encode(image_bytes).decode('utf-8')
