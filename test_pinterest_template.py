"""
Test the Pinterest-style ad template generator.
"""
import sys
sys.path.append('/Users/ravikumar/Desktop/meta API')

from services.ad_template_generator import get_template_generator
from PIL import Image

def test_nike_style_ad():
    """Create a Nike-style Pinterest ad."""
    print("Creating Nike-style Pinterest ad...")
    
    generator = get_template_generator()
    
    # Create ad like the Nike example
    ad_image = generator.create_pinterest_ad(
        headline="THE SHOE WORKS IF YOU DO.",
        description="The Nike Sweet Classic High is comfortable while still remaining in style. With great quality and a wide variety of colour options, these sneakers are perfect for casual use. Stay fly, stay fresh and get yourself a pair.",
        cta="JUST DO IT.",
        product_image=None,  # Will use placeholder for now
        brand_logo=None
    )
    
    # Save the ad
    output_path = "/Users/ravikumar/Desktop/meta API/test_pinterest_ad.png"
    ad_image.save(output_path)
    print(f"✅ Pinterest-style ad saved to: {output_path}")
    print(f"Size: {ad_image.size}")
    
    # Open it
    import subprocess
    subprocess.run(['open', output_path])

if __name__ == "__main__":
    test_nike_style_ad()
