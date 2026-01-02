"""
Professional ad template generator for creating Pinterest-style ads.
Creates layouts similar to Nike's "THE SHOE WORKS IF YOU DO." ad.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from typing import Optional, Tuple, Dict
import io
import requests
from loguru import logger
from bs4 import BeautifulSoup
import re


class AdTemplateGenerator:
    """Generate professional Pinterest-style ad templates."""
    
    # Standard ad sizes
    PINTEREST_SIZE = (1000, 1500)
    INSTAGRAM_SIZE = (1080, 1080)
    FACEBOOK_SIZE = (1200, 628)
    STORIES_SIZE = (1080, 1920)
    
    def __init__(self):
        """Initialize the template generator."""
        self.default_bg_color = (240, 240, 240)  # Light gray
        self.default_text_color = (0, 0, 0)  # Black
        
    def create_pinterest_ad(
        self,
        headline: str,
        description: str,
        cta: str,
        product_image: Optional[Image.Image] = None,
        brand_logo: Optional[Image.Image] = None,
        brand_colors: Optional[Dict[str, Tuple[int, int, int]]] = None
    ) -> Image.Image:
        """
        Create a Pinterest-style ad like the Nike example.
        
        Args:
            headline: Bold headline text (e.g., "THE SHOE WORKS IF YOU DO.")
            description: Product description
            cta: Call-to-action (e.g., "JUST DO IT.")
            product_image: Product photo (optional)
            brand_logo: Brand logo (optional)
            brand_colors: Dict with 'primary', 'secondary' colors
            
        Returns:
            PIL Image of the ad
        """
        # Create canvas
        width, height = self.PINTEREST_SIZE
        img = Image.new('RGB', (width, height), color=self.default_bg_color)
        draw = ImageDraw.Draw(img)
        
        # Load fonts
        try:
            # Bold font for headline
            headline_font = ImageFont.truetype(
                "/System/Library/Fonts/Helvetica.ttc", 
                80
            )
            # Regular font for description
            desc_font = ImageFont.truetype(
                "/System/Library/Fonts/Helvetica.ttc", 
                28
            )
            # Bold font for CTA
            cta_font = ImageFont.truetype(
                "/System/Library/Fonts/Helvetica.ttc", 
                50
            )
        except:
            headline_font = ImageFont.load_default()
            desc_font = ImageFont.load_default()
            cta_font = ImageFont.load_default()
        
        # Layout positions
        current_y = 100
        
        # 1. Draw headline (top, bold, centered)
        headline_lines = self._wrap_text(headline, headline_font, width - 100)
        for line in headline_lines:
            bbox = draw.textbbox((0, 0), line, font=headline_font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            draw.text((x, current_y), line, font=headline_font, fill=self.default_text_color)
            current_y += bbox[3] - bbox[1] + 20
        
        current_y += 50
        
        # 2. Draw product image (center)
        if product_image:
            # Resize to fit
            img_width = int(width * 0.7)
            img_height = int(height * 0.4)
            product_image = product_image.resize((img_width, img_height), Image.Resampling.LANCZOS)
            
            # Center it
            x = (width - img_width) // 2
            img.paste(product_image, (x, current_y))
            current_y += img_height + 50
        else:
            # Placeholder for product image
            placeholder_height = 400
            draw.rectangle(
                [(100, current_y), (width - 100, current_y + placeholder_height)],
                fill=(200, 200, 200),
                outline=self.default_text_color,
                width=2
            )
            current_y += placeholder_height + 50
        
        # 3. Draw description (centered)
        desc_lines = self._wrap_text(description, desc_font, width - 200)
        for line in desc_lines:
            bbox = draw.textbbox((0, 0), line, font=desc_font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            draw.text((x, current_y), line, font=desc_font, fill=self.default_text_color)
            current_y += bbox[3] - bbox[1] + 15
        
        current_y += 50
        
        # 4. Draw CTA (bold, centered)
        bbox = draw.textbbox((0, 0), cta, font=cta_font)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        draw.text((x, current_y), cta, font=cta_font, fill=self.default_text_color)
        current_y += bbox[3] - bbox[1] + 50
        
        # 5. Draw brand logo (bottom right)
        if brand_logo:
            logo_size = 100
            brand_logo = brand_logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
            img.paste(brand_logo, (width - logo_size - 50, height - logo_size - 50), brand_logo)
        
        logger.info("Created Pinterest-style ad template")
        return img
    
    def _wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list:
        """Wrap text to fit within max_width."""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = font.getbbox(test_line)
            if bbox[2] - bbox[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def extract_brand_colors(self, website_url: str) -> Dict[str, Tuple[int, int, int]]:
        """
        Extract brand colors from website.
        
        Args:
            website_url: URL of the website
            
        Returns:
            Dict with 'primary' and 'secondary' colors as RGB tuples
        """
        try:
            response = requests.get(website_url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0'
            })
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for common color patterns in CSS
            colors = {
                'primary': (0, 0, 0),  # Default black
                'secondary': (255, 255, 255)  # Default white
            }
            
            # Try to find colors in inline styles or meta tags
            # This is a simplified version - could be enhanced
            
            return colors
        except Exception as e:
            logger.error(f"Error extracting brand colors: {str(e)}")
            return {
                'primary': (0, 0, 0),
                'secondary': (255, 255, 255)
            }
    
    def extract_logo(self, website_url: str) -> Optional[Image.Image]:
        """
        Extract brand logo from website.
        
        Args:
            website_url: URL of the website
            
        Returns:
            PIL Image of the logo or None
        """
        try:
            response = requests.get(website_url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0'
            })
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for logo in common places
            logo_selectors = [
                'img[alt*="logo" i]',
                'img[class*="logo" i]',
                'img[id*="logo" i]',
                '.logo img',
                '#logo img'
            ]
            
            for selector in logo_selectors:
                logo_tag = soup.select_one(selector)
                if logo_tag and logo_tag.get('src'):
                    logo_url = logo_tag['src']
                    
                    # Make absolute URL
                    if logo_url.startswith('//'):
                        logo_url = 'https:' + logo_url
                    elif logo_url.startswith('/'):
                        from urllib.parse import urljoin
                        logo_url = urljoin(website_url, logo_url)
                    
                    # Download logo
                    logo_response = requests.get(logo_url, timeout=5)
                    logo_image = Image.open(io.BytesIO(logo_response.content))
                    logger.info(f"Extracted logo from {website_url}")
                    return logo_image
            
            return None
        except Exception as e:
            logger.error(f"Error extracting logo: {str(e)}")
            return None
    
    def image_to_bytes(self, image: Image.Image, format: str = "PNG") -> bytes:
        """Convert PIL Image to bytes."""
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format=format)
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()


# Singleton instance
_template_generator = None

def get_template_generator() -> AdTemplateGenerator:
    """Get or create the template generator instance."""
    global _template_generator
    if _template_generator is None:
        _template_generator = AdTemplateGenerator()
    return _template_generator
