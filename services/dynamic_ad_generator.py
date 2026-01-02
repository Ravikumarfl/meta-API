"""
Professional Dynamic Ad Generator
Inspired by urgency/scarcity examples - creates varied, professional ads.
NOT fixed templates - adapts to product, industry, and offer.
"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import io
import random
from typing import Optional, List
from loguru import logger


class ProfessionalDynamicAdGenerator:
    """Generate professional ads with urgency, scarcity, and variety."""
    
    def __init__(self):
        self.size = (1200, 628)
        
        # Color schemes for different industries/moods
        self.color_schemes = {
            'urgent': {'bg': '#FF4444', 'accent': '#FFD700', 'text': '#FFFFFF'},
            'premium': {'bg': '#1a1a1a', 'accent': '#FFD700', 'text': '#FFFFFF'},
            'fresh': {'bg': '#4ECDC4', 'accent': '#FF6B6B', 'text': '#FFFFFF'},
            'elegant': {'bg': '#2C3E50', 'accent': '#E74C3C', 'text': '#ECF0F1'},
            'vibrant': {'bg': '#9B59B6', 'accent': '#F1C40F', 'text': '#FFFFFF'},
        }
        
        # Urgency triggers
        self.urgency_messages = [
            "LIMITED TIME ONLY",
            "SALE ENDS SOON",
            "TODAY ONLY",
            "LAST CHANCE",
            "HURRY - ENDS MIDNIGHT",
            "24 HOURS LEFT",
            "DON'T MISS OUT"
        ]
        
        # Scarcity messages
        self.scarcity_messages = [
            "ONLY {} LEFT",
            "LIMITED STOCK",
            "EXCLUSIVE OFFER",
            "FIRST 100 CUSTOMERS",
            "WHILE SUPPLIES LAST",
            "ALMOST SOLD OUT"
        ]
    
    def create_dynamic_ad(
        self,
        brand_name: str,
        headline: str,
        description: str,
        price: Optional[str] = None,
        discount: Optional[str] = None
    ) -> Image.Image:
        """
        Create a professional ad with dynamic layout and urgency/scarcity.
        
        Args:
            brand_name: Brand/product name
            headline: Main headline
            description: Product description
            price: Price (e.g., "$99")
            discount: Discount percentage (e.g., "50% OFF")
        """
        # Choose random color scheme for variety
        scheme_name = random.choice(list(self.color_schemes.keys()))
        colors = self.color_schemes[scheme_name]
        
        # Choose random layout (3 different layouts)
        layout = random.choice(['top_banner', 'side_split', 'centered'])
        
        logger.info(f"Creating {scheme_name} ad with {layout} layout for {brand_name}")
        
        if layout == 'top_banner':
            return self._create_top_banner_ad(brand_name, headline, description, price, discount, colors)
        elif layout == 'side_split':
            return self._create_side_split_ad(brand_name, headline, description, price, discount, colors)
        else:
            return self._create_centered_ad(brand_name, headline, description, price, discount, colors)
    
    def _create_top_banner_ad(self, brand, headline, desc, price, discount, colors):
        """Layout 1: Top banner with urgency message."""
        img = Image.new('RGB', self.size, colors['bg'])
        draw = ImageDraw.Draw(img)
        
        try:
            f_huge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 90)
            f_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 55)
            f_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 35)
            f_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
        except:
            f_huge = f_large = f_medium = f_small = ImageFont.load_default()
        
        # Urgency banner at top
        urgency = random.choice(self.urgency_messages)
        draw.rectangle([(0, 0), (self.size[0], 80)], fill=colors['accent'])
        bbox = draw.textbbox((0, 0), urgency, font=f_medium)
        x = (self.size[0] - (bbox[2] - bbox[0])) // 2
        draw.text((x, 20), urgency, font=f_medium, fill='#000000')
        
        # Brand name
        draw.text((40, 110), brand.upper(), font=f_large, fill=colors['text'])
        
        # Headline (large, centered)
        words = headline.upper().split()
        y = 200
        for i in range(0, len(words), 2):
            line = ' '.join(words[i:i+2])
            bbox = draw.textbbox((0, 0), line, font=f_huge)
            x = (self.size[0] - (bbox[2] - bbox[0])) // 2
            draw.text((x, y), line, font=f_huge, fill=colors['text'])
            y += 85
        
        # Price (if provided)
        if price:
            draw.text((40, 480), price, font=f_huge, fill=colors['accent'])
        
        # Discount badge
        if discount:
            draw.rectangle([(self.size[0] - 250, 480), (self.size[0] - 40, 560)], fill=colors['accent'])
            bbox = draw.textbbox((0, 0), discount, font=f_large)
            x = self.size[0] - 145 - (bbox[2] - bbox[0]) // 2
            draw.text((x, 490), discount, font=f_large, fill='#000000')
        
        return img
    
    def _create_side_split_ad(self, brand, headline, desc, price, discount, colors):
        """Layout 2: Side split - text left, image right."""
        img = Image.new('RGB', self.size, colors['bg'])
        draw = ImageDraw.Draw(img)
        
        try:
            f_huge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 75)
            f_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
            f_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
        except:
            f_huge = f_large = f_medium = ImageFont.load_default()
        
        # Left side content
        draw.text((40, 40), brand.upper(), font=f_large, fill=colors['accent'])
        
        # Scarcity message
        scarcity = random.choice(self.scarcity_messages)
        if '{}' in scarcity:
            scarcity = scarcity.format(random.randint(5, 50))
        draw.text((40, 120), scarcity, font=f_medium, fill=colors['text'])
        
        # Headline
        words = headline.upper().split()
        y = 200
        for i in range(0, min(len(words), 4), 2):
            line = ' '.join(words[i:i+2])
            draw.text((40, y), line, font=f_huge, fill=colors['text'])
            y += 70
        
        # Price
        if price:
            draw.text((40, 480), price, font=f_huge, fill=colors['accent'])
        
        # Right side - product placeholder
        product_box = Image.new('RGB', (550, 580), '#FFFFFF')
        img.paste(product_box, (630, 24))
        
        return img
    
    def _create_centered_ad(self, brand, headline, desc, price, discount, colors):
        """Layout 3: Centered design with urgency."""
        img = Image.new('RGB', self.size, colors['bg'])
        draw = ImageDraw.Draw(img)
        
        try:
            f_huge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 85)
            f_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
            f_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
        except:
            f_huge = f_large = f_medium = ImageFont.load_default()
        
        # Brand at top center
        bbox = draw.textbbox((0, 0), brand.upper(), font=f_large)
        x = (self.size[0] - (bbox[2] - bbox[0])) // 2
        draw.text((x, 40), brand.upper(), font=f_large, fill=colors['accent'])
        
        # Urgency + Scarcity combined
        urgency = random.choice(self.urgency_messages)
        scarcity = random.choice(self.scarcity_messages)
        if '{}' in scarcity:
            scarcity = scarcity.format(random.randint(3, 25))
        
        message = f"{urgency} • {scarcity}"
        bbox = draw.textbbox((0, 0), message, font=f_medium)
        x = (self.size[0] - (bbox[2] - bbox[0])) // 2
        draw.text((x, 120), message, font=f_medium, fill=colors['text'])
        
        # Headline (centered, large)
        words = headline.upper().split()
        y = 220
        for i in range(0, min(len(words), 4), 2):
            line = ' '.join(words[i:i+2])
            bbox = draw.textbbox((0, 0), line, font=f_huge)
            x = (self.size[0] - (bbox[2] - bbox[0])) // 2
            draw.text((x, y), line, font=f_huge, fill=colors['text'])
            y += 80
        
        # Price and discount (bottom center)
        if price and discount:
            combined = f"{discount} • {price}"
            bbox = draw.textbbox((0, 0), combined, font=f_large)
            x = (self.size[0] - (bbox[2] - bbox[0])) // 2
            
            # Background box
            padding = 30
            draw.rectangle(
                [(x - padding, 500), (x + bbox[2] - bbox[0] + padding, 580)],
                fill=colors['accent']
            )
            draw.text((x, 510), combined, font=f_large, fill='#000000')
        
        return img
    
    def image_to_bytes(self, image: Image.Image) -> bytes:
        """Convert to bytes."""
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG', quality=95)
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()


# Singleton
_dynamic_gen = None

def get_dynamic_ad_generator():
    global _dynamic_gen
    if _dynamic_gen is None:
        _dynamic_gen = ProfessionalDynamicAdGenerator()
    return _dynamic_gen
