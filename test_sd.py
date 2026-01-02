"""
Test script for Stable Diffusion image generator.
"""
import sys
sys.path.append('/Users/ravikumar/Desktop/meta API')

from services.sd_image_generator import get_sd_generator
from loguru import logger

def test_image_generation():
    """Test generating a simple ad image."""
    logger.info("Starting Stable Diffusion test...")
    
    # Get generator
    generator = get_sd_generator()
    
    # Test simple generation
    logger.info("Generating test ad image for Nike...")
    image = generator.create_ad_image(
        website_name="Nike",
        product_description="athletic shoes and sportswear, running shoes, sneakers"
    )
    
    # Save test image
    output_path = "/Users/ravikumar/Desktop/meta API/test_sd_image.png"
    image.save(output_path)
    logger.info(f"Test image saved to: {output_path}")
    
    print(f"✅ Success! Image saved to: {output_path}")
    print(f"Image size: {image.size}")

if __name__ == "__main__":
    test_image_generation()
