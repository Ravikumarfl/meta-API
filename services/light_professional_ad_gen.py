"""
Professional Light-Background Ad Generator
Clean, modern ads with light colors and real product images.
"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import io
import random
from typing import Optional
from loguru import logger


class LightProfessionalAdGenerator:
    """Generate professional ads with light backgrounds and product images."""
    
    def __init__(self):
        self.size = (1200, 628)
        
        # Professional LIGHT color schemes
        self.color_schemes = {
            'clean_white': {'bg': '#FFFFFF', 'accent': '#FF6B6B', 'text': '#2C3E50', 'badge': '#FFE5E5'},
            'soft_cream': {'bg': '#FFF8F0', 'accent': '#E74C3C', 'text': '#34495E', 'badge': '#FFE4D6'},
            'light_gray': {'bg': '#F5F5F5', 'accent': '#3498DB', 'text': '#2C3E50', 'badge': '#E3F2FD'},
            'mint_fresh': {'bg': '#F0FFF4', 'accent': '#27AE60', 'text': '#1E3A28', 'badge': '#D4EDDA'},
            'sky_blue': {'bg': '#EBF5FB', 'accent': '#2980B9', 'text': '#1C2833', 'badge': '#D6EAF8'},
        }
        
        # Urgency messages
        self.urgency_messages = [
            "LIMITED TIME",
            "SALE ENDS SOON",
            "TODAY ONLY",
            "LAST CHANCE",
            "HURRY",
        ]
        
        # Scarcity messages
        self.scarcity_messages = [
            "ONLY {} LEFT",
            "LIMITED STOCK",
            "EXCLUSIVE",
            "ALMOST GONE",
        ]
    
    def _generate_product_image(self, brand_name: str, description: str) -> Image.Image:
        """Generate product image with SD or clean placeholder."""
        try:
            from services.sd_image_generator import get_sd_generator
            
            sd_gen = get_sd_generator()
            
            prompt = f"""professional product photography, {brand_name} product,
            {description}, white background, studio lighting, commercial photo,
            high resolution, sharp focus, clean, professional, 8k"""
            
            negative_prompt = """text, watermark, blurry, low quality, dark"""
            
            product_img = sd_gen.generate_image(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=500,
                height=500,
                num_inference_steps=35
            )
            
            logger.info(f"Generated SD product image for {brand_name}")
            return product_img
            
        except Exception as e:
            logger.warning(f"SD failed, using placeholder: {str(e)}")
            # Clean placeholder
            placeholder = Image.new('RGB', (500, 500), '#FFFFFF')
            draw = ImageDraw.Draw(placeholder)
            
            # Add subtle border
            draw.rectangle([(10, 10), (490, 490)], outline='#E0E0E0', width=2)
            
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 35)
            except:
                font = ImageFont.load_default()
            
            text = f"{brand_name}\nProduct Image"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (500 - (bbox[2] - bbox[0])) // 2
            y = (500 - (bbox[3] - bbox[1])) // 2
            draw.text((x, y), text, font=font, fill='#BDBDBD', align='center')
            
            return placeholder
    
    def create_professional_ad(
        self,
        brand_name: str,
        headline: str,
        description: str,
        price: Optional[str] = None,
        discount: Optional[str] = None
    ) -> Image.Image:
        """Create professional ad with light background."""
        
        # Choose random light color scheme
        scheme_name = random.choice(list(self.color_schemes.keys()))
        colors = self.color_schemes[scheme_name]
        
        logger.info(f"Creating {scheme_name} professional ad for {brand_name}")
        
        # Create base image with light background
        img = Image.new('RGB', self.size, colors['bg'])
        draw = ImageDraw.Draw(img)
        
        # Load fonts
        try:
            f_huge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 70)
            f_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 45)
            f_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
            f_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
        except:
            f_huge = f_large = f_medium = f_small = ImageFont.load_default()
        
        # LEFT SIDE: Text content
        # Brand name
        draw.text((40, 40), brand_name.upper(), font=f_large, fill=colors['text'])
        
        # Urgency badge
        urgency = random.choice(self.urgency_messages)
        draw.rectangle([(40, 110), (300, 160)], fill=colors['badge'])
        draw.text((50, 120), urgency, font=f_medium, fill=colors['accent'])
        
        # Headline (large, bold)
        words = headline.upper().split()
        y = 200
        for i in range(0, min(len(words), 4), 2):
            line = ' '.join(words[i:i+2])
            draw.text((40, y), line, font=f_huge, fill=colors['text'])
            y += 65
        
        # Price and discount
        if price:
            draw.text((40, 450), price, font=f_huge, fill=colors['accent'])
        
        if discount:
            draw.rectangle([(40, 540), (280, 590)], fill=colors['accent'])
            bbox = draw.textbbox((0, 0), discount, font=f_large)
            x = 160 - (bbox[2] - bbox[0]) // 2
            draw.text((x, 545), discount, font=f_large, fill='#FFFFFF')
        
        # RIGHT SIDE: Product image
        product_img = self._generate_product_image(brand_name, description)
        
        # Resize if needed
        if product_img.size != (500, 500):
            product_img = product_img.resize((500, 500), Image.Resampling.LANCZOS)
        
        # Paste product image on right side
        img.paste(product_img, (660, 64))
        
        # Add subtle shadow/border around product
        draw.rectangle([(655, 59), (1165, 569)], outline='#D0D0D0', width=2)
        
        logger.info(f"Created professional light-background ad for {brand_name}")
        return img
    
    def image_to_bytes(self, image: Image.Image) -> bytes:
        """Convert to bytes."""
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG', quality=95)
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()


# Singleton
_light_gen = None

def get_light_professional_generator():
    global _light_gen
    if _light_gen is None:
        _light_gen = LightProfessionalAdGenerator()
    return _light_gen
