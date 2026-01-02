"""
Stable Diffusion image generator for creating professional ad images.
Uses local Stable Diffusion model - completely free!
"""
from diffusers import StableDiffusionPipeline
import torch
from PIL import Image
import io
from typing import Optional, List, Tuple
from loguru import logger
import os


class StableDiffusionImageGenerator:
    """Generate professional images using Stable Diffusion."""
    
    def __init__(self, model_id: str = "runwayml/stable-diffusion-v1-5"):
        """
        Initialize Stable Diffusion pipeline.
        
        Args:
            model_id: HuggingFace model ID (default: SD 1.5)
        """
        self.model_id = model_id
        self.pipe = None
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        logger.info(f"Using device: {self.device}")
        
    def load_model(self):
        """Load the Stable Diffusion model (lazy loading)."""
        if self.pipe is None:
            logger.info(f"Loading Stable Diffusion model: {self.model_id}")
            self.pipe = StableDiffusionPipeline.from_pretrained(
                self.model_id,
                torch_dtype=torch.float32  # Use float32 for MPS
            )
            self.pipe = self.pipe.to(self.device)
            logger.info("Model loaded successfully")
    
    def generate_image(
        self,
        prompt: str,
        negative_prompt: str = "ugly, blurry, low quality, distorted",
        width: int = 1200,
        height: int = 628,
        num_inference_steps: int = 30,
        guidance_scale: float = 7.5
    ) -> Image.Image:
        """
        Generate a single image from prompt.
        
        Args:
            prompt: Description of image to generate
            negative_prompt: What to avoid in the image
            width: Image width (default: 1200 for Meta ads)
            height: Image height (default: 628 for Meta ads)
            num_inference_steps: Quality (higher = better but slower)
            guidance_scale: How closely to follow prompt
            
        Returns:
            PIL Image
        """
        self.load_model()
        
        logger.info(f"Generating image: {prompt[:50]}...")
        
        # Generate image
        with torch.no_grad():
            result = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale
            )
        
        image = result.images[0]
        logger.info("Image generated successfully")
        return image
    
    def generate_multiple_variations(
        self,
        base_prompt: str,
        num_variations: int = 3,
        **kwargs
    ) -> List[Image.Image]:
        """
        Generate multiple variations of an image.
        
        Args:
            base_prompt: Base description
            num_variations: Number of variations to generate
            **kwargs: Additional arguments for generate_image
            
        Returns:
            List of PIL Images
        """
        images = []
        
        # Create variations by slightly modifying the prompt
        variations = [
            f"{base_prompt}, professional photography",
            f"{base_prompt}, vibrant colors, high quality",
            f"{base_prompt}, modern design, clean aesthetic"
        ]
        
        for i, prompt in enumerate(variations[:num_variations]):
            logger.info(f"Generating variation {i+1}/{num_variations}")
            image = self.generate_image(prompt, **kwargs)
            images.append(image)
        
        return images
    
    def create_ad_image(
        self,
        website_name: str,
        product_description: str,
        brand_colors: Optional[List[str]] = None
    ) -> Image.Image:
        """
        Create a professional ad image for a product/website.
        
        Args:
            website_name: Name of the website/brand
            product_description: Description of product/service
            brand_colors: Optional list of hex colors
            
        Returns:
            PIL Image optimized for Meta ads
        """
        # Create detailed prompt for ad image
        prompt = f"""professional marketing advertisement for {website_name}, 
        {product_description}, 
        high quality product photography, 
        clean modern design, 
        commercial advertising style, 
        professional lighting, 
        sharp focus, 
        vibrant colors,
        4k resolution"""
        
        negative_prompt = """ugly, blurry, low quality, distorted, 
        text, watermark, logo, signature, 
        amateur, poor lighting, grainy"""
        
        image = self.generate_image(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=1200,
            height=628,
            num_inference_steps=40  # Higher quality for ads
        )
        
        return image
    
    def image_to_bytes(self, image: Image.Image, format: str = "PNG") -> bytes:
        """Convert PIL Image to bytes."""
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format=format)
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()


# Singleton instance
_sd_generator = None

def get_sd_generator() -> StableDiffusionImageGenerator:
    """Get or create the Stable Diffusion generator instance."""
    global _sd_generator
    if _sd_generator is None:
        _sd_generator = StableDiffusionImageGenerator()
    return _sd_generator
