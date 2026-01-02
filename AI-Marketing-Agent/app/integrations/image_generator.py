"""Image generation and handling for Facebook ads."""

from app.core.config import get_settings
from loguru import logger
import requests
from pathlib import Path
import uuid

settings = get_settings()


class ImageGenerator:
    """Download and prepare images for Facebook ads."""
    
    def __init__(self):
        self.temp_dir = Path("temp_images")
        self.temp_dir.mkdir(exist_ok=True)
    
    def get_ad_image_from_website(self, website_images: list) -> str:
        """
        Download the best image from website for ad use.
        
        Args:
            website_images: List of image URLs from website
            
        Returns:
            Path to the downloaded image
        """
        try:
            if not website_images:
                logger.warning("No images found on website")
                return None
            
            # Use the first available image
            image_url = website_images[0]
            logger.info(f"Downloading image from website: {image_url}")
            
            # Download the image
            image_path = self._download_image(image_url)
            
            logger.info(f"Image downloaded and saved: {image_path}")
            return str(image_path)
            
        except Exception as e:
            logger.error(f"Error downloading website image: {str(e)}")
            return None
    
    def download_image_from_url(self, url: str) -> str:
        """
        Download an image from a URL.
        
        Args:
            url: Image URL
            
        Returns:
            Path to the downloaded image
        """
        try:
            return str(self._download_image(url))
        except Exception as e:
            logger.error(f"Error downloading image: {str(e)}")
            return None
    
    def _download_image(self, url: str) -> Path:
        """Download image from URL and save locally."""
        try:
            # Add headers to avoid blocking
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, timeout=30, headers=headers)
            response.raise_for_status()
            
            # Generate unique filename
            filename = f"ad_image_{uuid.uuid4().hex[:8]}.png"
            filepath = self.temp_dir / filename
            
            # Save image
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            return filepath
            
        except Exception as e:
            logger.error(f"Error in _download_image: {str(e)}")
            raise
    
    def cleanup_temp_images(self):
        """Clean up temporary image files."""
        try:
            for file in self.temp_dir.glob("*.png"):
                file.unlink()
            logger.info("Cleaned up temporary images")
        except Exception as e:
            logger.error(f"Error cleaning up images: {str(e)}")
