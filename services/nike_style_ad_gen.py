"""
PROFESSIONAL Nike-Style Ad Generator - FIXED VERSION
Massive headlines, real product images, professional quality.
"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import io
from typing import Optional
from loguru import logger


class ProfessionalNikeAdGenerator:
    """Generate truly professional Nike-style ads."""
    
    def __init__(self):
        self.size = (1200, 628)
    
    def _generate_product_image(self, brand_name: str, description: str) -> Image.Image:
        """Generate high-quality product image."""
        try:
            from services.sd_image_generator import get_sd_generator
            
            sd_gen = get_sd_generator()
            
            # Enhanced prompt for better quality
            prompt = f"""professional commercial product photography, {brand_name} flagship product,
            {description}, pure white background, professional studio lighting, 
            high-end commercial photography, sharp focus, product showcase,
            marketing campaign quality, award-winning photography, 8k ultra HD"""
            
            negative_prompt = """text, watermark, logo, words, letters, blurry, 
            low quality, amateur, dark, cluttered, messy, poor lighting"""
            
            # Generate larger, higher quality image
            product_img = sd_gen.generate_image(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=600,
                height=450,
                num_inference_steps=50  # Higher quality
            )
            
            # Enhance image quality
            enhancer = ImageEnhance.Sharpness(product_img)
            product_img = enhancer.enhance(1.5)
            
            enhancer = ImageEnhance.Contrast(product_img)
            product_img = enhancer.enhance(1.2)
            
            logger.info(f"Generated professional product image for {brand_name}")
            return product_img
            
        except Exception as e:
            logger.error(f"SD generation failed: {str(e)}")
            # Better placeholder
            placeholder = Image.new('RGB', (600, 450), '#F5F5F5')
            draw = ImageDraw.Draw(placeholder)
            
            # Add product box outline
            draw.rectangle([(50, 50), (550, 400)], outline='#CCCCCC', width=3)
            
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
            except:
                font = ImageFont.load_default()
            
            text = f"{brand_name}\nPRODUCT"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (600 - (bbox[2] - bbox[0])) // 2
            y = (450 - (bbox[3] - bbox[1])) // 2
            draw.text((x, y), text, font=font, fill='#999999', align='center')
            
            return placeholder
    
    def create_professional_ad(
        self,
        brand_name: str,
        headline: str,
        description: str
    ) -> Image.Image:
        """
        Create PROFESSIONAL Nike-style ad.
        
        Layout:
        1. MASSIVE headline (100pt+, bold, top)
        2. Large product image (center)
        3. Description (readable, below)
        4. Bold tagline (bottom)
        """
        
        # Clean light gray background
        img = Image.new('RGB', self.size, '#DEDEDE')
        draw = ImageDraw.Draw(img)
        
        # Load fonts - MUCH BIGGER
        try:
            f_headline = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 95)  # MASSIVE
            f_desc = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)  # Readable
            f_tagline = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 45)  # Bold
        except:
            f_headline = f_desc = f_tagline = ImageFont.load_default()
        
        # 1. MASSIVE HEADLINE - Top
        headline_text = headline.upper()
        
        # Split into lines
        words = headline_text.split()
        lines = []
        current = []
        
        for word in words:
            test = ' '.join(current + [word])
            bbox = draw.textbbox((0, 0), test, font=f_headline)
            if bbox[2] - bbox[0] <= 1150:
                current.append(word)
            else:
                if current:
                    lines.append(' '.join(current))
                current = [word]
        if current:
            lines.append(' '.join(current))
        
        # Draw headline (centered, bold)
        y = 15
        for line in lines[:2]:
            bbox = draw.textbbox((0, 0), line, font=f_headline)
            x = (self.size[0] - (bbox[2] - bbox[0])) // 2
            # Shadow for depth
            draw.text((x+2, y+2), line, font=f_headline, fill='#666666')
            # Main text
            draw.text((x, y), line, font=f_headline, fill='#000000')
            y += 90
        
        # 2. PRODUCT IMAGE - Center, large
        product_img = self._generate_product_image(brand_name, description)
        
        # Center the image
        img_x = (self.size[0] - 600) // 2
        img_y = 200
        img.paste(product_img, (img_x, img_y))
        
        # 3. DESCRIPTION - Below image
        desc_y = 465
        
        # Wrap text
        words = description.split()
        lines = []
        current = []
        
        for word in words:
            test = ' '.join(current + [word])
            bbox = draw.textbbox((0, 0), test, font=f_desc)
            if bbox[2] - bbox[0] <= 1000:
                current.append(word)
            else:
                if current:
                    lines.append(' '.join(current))
                current = [word]
        if current:
            lines.append(' '.join(current))
        
        # Draw description (centered)
        for i, line in enumerate(lines[:2]):
            bbox = draw.textbbox((0, 0), line, font=f_desc)
            x = (self.size[0] - (bbox[2] - bbox[0])) // 2
            draw.text((x, desc_y + i * 28), line, font=f_desc, fill='#1A1A1A')
        
        # 4. TAGLINE - Bottom, bold
        tagline = f"JUST DO IT. - {brand_name.upper()}"
        bbox = draw.textbbox((0, 0), tagline, font=f_tagline)
        x = (self.size[0] - (bbox[2] - bbox[0])) // 2
        draw.text((x, 570), tagline, font=f_tagline, fill='#000000')
        
        logger.info(f"Created PROFESSIONAL Nike-style ad for {brand_name}")
        return img
    
    def image_to_bytes(self, image: Image.Image) -> bytes:
        """Convert to bytes."""
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG', quality=95)
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()


# Singleton
_pro_nike_gen = None

def get_professional_nike_generator():
    global _pro_nike_gen
    if _pro_nike_gen is None:
        _pro_nike_gen = ProfessionalNikeAdGenerator()
    return _pro_nike_gen
