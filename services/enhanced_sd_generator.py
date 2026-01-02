"""
Enhanced Stable Diffusion image generator for professional ad images.
Uses advanced prompt engineering for high-quality marketing visuals.
"""
from diffusers import StableDiffusionPipeline
import torch
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import io
from typing import Optional, List, Dict
from loguru import logger


class EnhancedSDAdGenerator:
    """Generate professional ad images using Stable Diffusion with advanced prompts."""
    
    def __init__(self, model_id: str = "runwayml/stable-diffusion-v1-5"):
        self.model_id = model_id
        self.pipe = None
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        logger.info(f"Enhanced SD Generator using device: {self.device}")
        
        # Professional photography styles for different industries
        self.industry_styles = {
            'tech': 'futuristic, sleek, minimalist, high-tech, modern',
            'fashion': 'elegant, stylish, trendy, luxury, high-fashion photography',
            'food': 'appetizing, fresh, vibrant, food photography, professional lighting',
            'fitness': 'energetic, dynamic, athletic, motivational, action shot',
            'beauty': 'glamorous, elegant, soft lighting, beauty photography, professional',
            'automotive': 'sleek, powerful, dynamic, automotive photography, showroom quality',
            'real_estate': 'spacious, luxurious, architectural photography, professional',
            'ecommerce': 'product photography, clean background, professional lighting, commercial'
        }
    
    def load_model(self):
        """Load SD model with optimizations."""
        if self.pipe is None:
            logger.info(f"Loading enhanced SD model: {self.model_id}")
            self.pipe = StableDiffusionPipeline.from_pretrained(
                self.model_id,
                torch_dtype=torch.float32,
                safety_checker=None  # Disable for faster generation
            )
            self.pipe = self.pipe.to(self.device)
            # Enable memory optimizations
            if self.device == "mps":
                self.pipe.enable_attention_slicing()
            logger.info("Enhanced SD model loaded")
    
    def detect_industry(self, website_name: str, description: str) -> str:
        """Detect industry from website name and description."""
        text = f"{website_name} {description}".lower()
        
        keywords = {
            'tech': ['software', 'app', 'technology', 'digital', 'ai', 'tech', 'computer'],
            'fashion': ['clothing', 'fashion', 'apparel', 'style', 'wear', 'boutique'],
            'food': ['food', 'restaurant', 'cafe', 'dining', 'cuisine', 'meal'],
            'fitness': ['fitness', 'gym', 'workout', 'exercise', 'sports', 'athletic'],
            'beauty': ['beauty', 'cosmetics', 'skincare', 'makeup', 'spa'],
            'automotive': ['car', 'auto', 'vehicle', 'automotive', 'drive'],
            'real_estate': ['real estate', 'property', 'home', 'house', 'apartment'],
            'ecommerce': ['shop', 'store', 'buy', 'product', 'ecommerce', 'retail']
        }
        
        for industry, words in keywords.items():
            if any(word in text for word in words):
                return industry
        
        return 'ecommerce'  # Default
    
    def create_professional_ad_image(
        self,
        website_name: str,
        headline: str,
        description: str,
        offer: str = "Special Offer"
    ) -> Image.Image:
        """
        Create a professional ad image with product focus.
        
        Args:
            website_name: Brand name
            headline: Ad headline
            description: Product/service description
            offer: Special offer text
            
        Returns:
            Professional ad image (1200x628)
        """
        self.load_model()
        
        # Detect industry for appropriate style
        industry = self.detect_industry(website_name, description)
        style = self.industry_styles.get(industry, self.industry_styles['ecommerce'])
        
        logger.info(f"Creating {industry} ad for {website_name}")
        
        # Create highly detailed prompt for professional ad
        prompt = f"""professional commercial advertisement photography, 
        {description}, 
        {style},
        studio lighting, 
        high-end marketing campaign,
        professional product shot,
        commercial photography,
        ultra detailed,
        8k resolution,
        sharp focus,
        vibrant saturated colors,
        perfect composition,
        advertising quality,
        magazine cover style,
        award-winning photography,
        professional grade,
        masterpiece"""
        
        # Comprehensive negative prompt
        negative_prompt = """ugly, blurry, low quality, distorted, deformed,
        amateur, poor lighting, grainy, pixelated, artifacts,
        text, watermark, logo, signature, words, letters,
        bad anatomy, poorly drawn, sketch, cartoon,
        oversaturated, underexposed, overexposed,
        noise, jpeg artifacts, compression,
        unprofessional, low resolution"""
        
        # Generate base image with high quality settings
        logger.info("Generating professional ad image...")
        with torch.no_grad():
            result = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=1200,
                height=628,
                num_inference_steps=50,  # Higher for better quality
                guidance_scale=8.5  # Strong adherence to prompt
            )
        
        image = result.images[0]
        
        # Post-process for ad quality
        image = self.enhance_image(image)
        
        # Add text overlay
        image = self.add_text_overlay(image, website_name, headline, offer)
        
        logger.info("Professional ad image created")
        return image
    
    def enhance_image(self, image: Image.Image) -> Image.Image:
        """Enhance image quality for ads."""
        # Increase sharpness
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.3)
        
        # Increase color saturation
        enhancer = ImageEnhance.Color(image)
        image = enhancer.enhance(1.2)
        
        # Increase contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.1)
        
        return image
    
    def add_text_overlay(
        self,
        image: Image.Image,
        brand_name: str,
        headline: str,
        offer: str
    ) -> Image.Image:
        """Add professional text overlay to image."""
        # Create a copy to draw on
        img = image.copy()
        draw = ImageDraw.Draw(img)
        
        # Try to load professional fonts
        try:
            font_brand = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 60)
            font_headline = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 80)
            font_offer = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
        except:
            font_brand = font_headline = font_offer = ImageFont.load_default()
        
        # Add semi-transparent overlay for text readability
        overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        # Top gradient overlay
        for i in range(200):
            alpha = int(180 * (1 - i/200))
            overlay_draw.rectangle([(0, i), (1200, i+1)], fill=(0, 0, 0, alpha))
        
        # Bottom gradient overlay
        for i in range(200):
            alpha = int(180 * (i/200))
            overlay_draw.rectangle([(0, 628-200+i), (1200, 628-200+i+1)], fill=(0, 0, 0, alpha))
        
        # Composite overlay
        img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
        draw = ImageDraw.Draw(img)
        
        # Draw brand name (top)
        bbox = draw.textbbox((0, 0), brand_name.upper(), font=font_brand)
        x = (1200 - (bbox[2] - bbox[0])) // 2
        draw.text((x+3, 33), brand_name.upper(), font=font_brand, fill='#000000')
        draw.text((x, 30), brand_name.upper(), font=font_brand, fill='#FFFFFF')
        
        # Draw headline (center)
        # Split headline into words for multi-line
        words = headline.upper().split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font_headline)
            if bbox[2] - bbox[0] <= 1100:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
        
        # Draw headline lines
        y_start = 250
        for i, line in enumerate(lines[:2]):  # Max 2 lines
            bbox = draw.textbbox((0, 0), line, font=font_headline)
            x = (1200 - (bbox[2] - bbox[0])) // 2
            y = y_start + (i * 90)
            # Shadow
            draw.text((x+4, y+4), line, font=font_headline, fill='#000000')
            # Main text
            draw.text((x, y), line, font=font_headline, fill='#FFFFFF')
        
        # Draw offer (bottom)
        if offer:
            bbox = draw.textbbox((0, 0), offer.upper(), font=font_offer)
            x = (1200 - (bbox[2] - bbox[0])) // 2
            y = 540
            
            # Yellow background for offer
            padding = 20
            draw.rectangle(
                [(x - padding, y - 10), (x + bbox[2] - bbox[0] + padding, y + 60)],
                fill='#FFD700'
            )
            draw.text((x, y), offer.upper(), font=font_offer, fill='#000000')
        
        return img
    
    def create_product_focused_image(
        self,
        product_name: str,
        product_category: str,
        style_keywords: List[str] = None
    ) -> Image.Image:
        """Create product-focused image for ecommerce."""
        self.load_model()
        
        style = ', '.join(style_keywords) if style_keywords else 'professional, clean, modern'
        
        prompt = f"""professional product photography of {product_name},
        {product_category},
        {style},
        white background,
        studio lighting,
        commercial product shot,
        high resolution,
        sharp focus,
        perfect lighting,
        ecommerce photography,
        professional grade,
        8k quality"""
        
        negative_prompt = """background, scenery, people, text, watermark,
        blurry, low quality, amateur, poor lighting"""
        
        with torch.no_grad():
            result = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=1200,
                height=628,
                num_inference_steps=50,
                guidance_scale=9.0
            )
        
        return self.enhance_image(result.images[0])
    
    def image_to_bytes(self, image: Image.Image) -> bytes:
        """Convert to bytes."""
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG', quality=95)
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()


# Singleton
_enhanced_sd = None

def get_enhanced_sd_generator():
    global _enhanced_sd
    if _enhanced_sd is None:
        _enhanced_sd = EnhancedSDAdGenerator()
    return _enhanced_sd
