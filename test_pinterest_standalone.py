"""
Standalone test for Pinterest-style ad template.
"""
from PIL import Image, ImageDraw, ImageFont

def create_nike_ad():
    """Create a Nike-style Pinterest ad."""
    # Create canvas (Pinterest size)
    width, height = 1000, 1500
    img = Image.new('RGB', (width, height), color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    
    # Load fonts
    try:
        headline_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 80)
        desc_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        cta_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
    except:
        headline_font = ImageFont.load_default()
        desc_font = ImageFont.load_default()
        cta_font = ImageFont.load_default()
    
    # Content
    headline = "THE SHOE WORKS IF YOU DO."
    description = "The Nike Sweet Classic High is comfortable while still remaining in style."
    cta = "JUST DO IT."
    
    current_y = 100
    
    # Draw headline
    bbox = draw.textbbox((0, 0), headline, font=headline_font)
    text_width = bbox[2] - bbox[0]
    x = (width - text_width) // 2
    draw.text((x, current_y), headline, font=headline_font, fill=(0, 0, 0))
    current_y += bbox[3] - bbox[1] + 80
    
    # Draw product image placeholder
    draw.rectangle(
        [(100, current_y), (width - 100, current_y + 500)],
        fill=(200, 200, 200),
        outline=(0, 0, 0),
        width=3
    )
    draw.text((width//2 - 150, current_y + 230), "PRODUCT IMAGE", font=cta_font, fill=(100, 100, 100))
    current_y += 550
    
    # Draw description
    bbox = draw.textbbox((0, 0), description, font=desc_font)
    text_width = bbox[2] - bbox[0]
    x = (width - text_width) // 2
    draw.text((x, current_y), description, font=desc_font, fill=(0, 0, 0))
    current_y += bbox[3] - bbox[1] + 80
    
    # Draw CTA
    bbox = draw.textbbox((0, 0), cta, font=cta_font)
    text_width = bbox[2] - bbox[0]
    x = (width - text_width) // 2
    draw.text((x, current_y), cta, font=cta_font, fill=(0, 0, 0))
    
    # Save
    output_path = "/Users/ravikumar/Desktop/meta API/nike_pinterest_style.png"
    img.save(output_path)
    print(f"✅ Nike-style Pinterest ad created: {output_path}")
    print(f"Size: {img.size}")
    
    # Open it
    import subprocess
    subprocess.run(['open', output_path])

if __name__ == "__main__":
    create_nike_ad()
