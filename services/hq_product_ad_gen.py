"""
High-Quality Product-Focused Ad Generator
Clean layout: Product name (top) → Product image (center) → Offers (bottom)
"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import io
from typing import Optional
from loguru import logger


class HighQualityProductAdGenerator:
    """Generate high-quality product-focused ads."""
    
    def __init__(self):
        self.size = (1200, 628)
    
    def _generate_product_image(self, brand_name: str, description: str) -> Image.Image:
        """Generate high-quality product image with Stable Diffusion."""
        try:
            from services.sd_image_generator import get_sd_generator
            
            sd_gen = get_sd_generator()
            
            # Professional product photography prompt
            prompt = f"""professional product photography, {brand_name} product,
            {description}, white background, studio lighting, commercial photography,
            high resolution, sharp focus, clean, professional, award-winning, 8k quality"""
            
            negative_prompt = """text, watermark, logo, words, letters, blurry, 
            low quality, amateur, dark background, cluttered"""
            
            # Generate 600x400 product image
            product_img = sd_gen.generate_image(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=600,
                height=400,
                num_inference_steps=40
            )
            
            logger.info(f"Generated high-quality SD product image for {brand_name}")
            return product_img
            
        except Exception as e:
            logger.warning(f"SD generation failed: {str(e)}")
            # Clean placeholder
            placeholder = Image.new('RGB', (600, 400), '#FFFFFF')
            draw = ImageDraw.Draw(placeholder)
            
            # Border
            draw.rectangle([(5, 5), (595, 395)], outline='#E0E0E0', width=3)
            
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
            except:
                font = ImageFont.load_default()
            
            text = f"{brand_name}\nProduct"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (600 - (bbox[2] - bbox[0])) // 2
            y = (400 - (bbox[3] - bbox[1])) // 2
            draw.text((x, y), text, font=font, fill='#BDBDBD', align='center')
            
            return placeholder
    
    def create_product_ad(
        self,
        product_name: str,
        description: str,
        price: Optional[str] = None,
        discount: Optional[str] = None,
        features: Optional[str] = None
    ) -> Image.Image:
        """
        Create high-quality product ad.
        
        Layout:
        - Top: Product name (HUGE, centered)
        - Center: Product image (SD-generated, 600x400)
        - Bottom: Offers, price, features
        """
        
        # Clean white background
        img = Image.new('RGB', self.size, '#FFFFFF')
        draw = ImageDraw.Draw(img)
        
        # Load fonts
        try:
            f_product = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 85)  # HUGE
            f_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 45)
            f_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
            f_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
        except:
            f_product = f_large = f_medium = f_small = ImageFont.load_default()
        
        # 1. PRODUCT NAME - Top center, HUGE
        product_text = product_name.upper()
        bbox = draw.textbbox((0, 0), product_text, font=f_product)
        x = (self.size[0] - (bbox[2] - bbox[0])) // 2
        
        # Shadow for depth
        draw.text((x+3, 23), product_text, font=f_product, fill='#CCCCCC')
        # Main text
        draw.text((x, 20), product_text, font=f_product, fill='#2C3E50')
        
        # 2. PRODUCT IMAGE - Center, large
        product_img = self._generate_product_image(product_name, description)
        
        # Position image in center
        img_x = (self.size[0] - 600) // 2
        img_y = 130
        img.paste(product_img, (img_x, img_y))
        
        # Subtle shadow/border around image
        draw.rectangle([(img_x-2, img_y-2), (img_x+602, img_y+402)], outline='#D0D0D0', width=2)
        
        # 3. BOTTOM SECTION - Offers, price, features
        bottom_y = 550
        
        # Left side: Price and discount
        if price:
            draw.text((40, bottom_y), price, font=f_large, fill='#E74C3C')
        
        if discount:
            discount_x = 200 if price else 40
            # Discount badge
            draw.rectangle([(discount_x, bottom_y), (discount_x + 200, bottom_y + 55)], fill='#E74C3C')
            bbox = draw.textbbox((0, 0), discount, font=f_medium)
            text_x = discount_x + 100 - (bbox[2] - bbox[0]) // 2
            draw.text((text_x, bottom_y + 10), discount, font=f_medium, fill='#FFFFFF')
        
        # Right side: Features/offers
        if features:
            # Wrap features text
            words = features.split()
            lines = []
            current = []
            for word in words:
                test = ' '.join(current + [word])
                bbox = draw.textbbox((0, 0), test, font=f_small)
                if bbox[2] - bbox[0] <= 500:
                    current.append(word)
                else:
                    if current:
                        lines.append(' '.join(current))
                    current = [word]
            if current:
                lines.append(' '.join(current))
            
            # Draw features on right
            feature_x = 650
            for i, line in enumerate(lines[:2]):
                draw.text((feature_x, bottom_y + i * 28), line, font=f_small, fill='#34495E')
        
        logger.info(f"Created high-quality product ad for {product_name}")
        return img
    
    def image_to_bytes(self, image: Image.Image) -> bytes:
        """Convert to bytes."""
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG', quality=95)
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()


# Singleton
_hq_gen = None

def get_hq_product_generator():
    global _hq_gen
    if _hq_gen is None:
        _hq_gen = HighQualityProductAdGenerator()
    return _hq_gen
