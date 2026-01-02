"""
Simple test script for Stable Diffusion image generator.
"""
from diffusers import StableDiffusionPipeline
import torch
from PIL import Image
from loguru import logger

def test_sd():
    """Test Stable Diffusion image generation."""
    logger.info("Loading Stable Diffusion model...")
    
    # Check device
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    logger.info(f"Using device: {device}")
    
    # Load model
    pipe = StableDiffusionPipeline.from_pretrained(
        "runwayml/stable-diffusion-v1-5",
        torch_dtype=torch.float32
    )
    pipe = pipe.to(device)
    
    logger.info("Model loaded! Generating test image...")
    
    # Generate image
    prompt = "professional marketing advertisement for Nike athletic shoes, high quality product photography, clean modern design, vibrant colors"
    
    with torch.no_grad():
        result = pipe(
            prompt=prompt,
            width=1200,
            height=628,
            num_inference_steps=30
        )
    
    image = result.images[0]
    
    # Save
    output_path = "/Users/ravikumar/Desktop/meta API/test_nike_ad.png"
    image.save(output_path)
    
    print(f"✅ Success! Image saved to: {output_path}")
    print(f"Image size: {image.size}")
    logger.info("Test complete!")

if __name__ == "__main__":
    test_sd()
