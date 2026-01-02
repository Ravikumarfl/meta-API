import os
from PIL import Image, ImageDraw
from html2image import Html2Image
import datetime

def create_brand_background(width, height, output_path):
    """
    Generates a background image with a specific gradient matching the reference.
    Reference uses a dark overlay, so we'll make a nice base gradient.
    """
    # Create the base gradient (Blue to Indigo)
    base = Image.new('RGB', (width, height), (74, 144, 226)) # Soft Blue
    top = Image.new('RGB', (width, height), (135, 62, 255)) # Violet
    
    mask = Image.new('L', (width, height))
    mask_data = []
    
    # Diagonal gradient
    for y in range(height):
        for x in range(width):
            mask_data.append(int(255 * (x + y) / (width + height)))
            
    mask.putdata(mask_data)
    base.paste(top, (0, 0), mask)
    
    # Save
    base.save(output_path)
    print(f"✅ Generated brand background: {output_path}")
    return os.path.abspath(output_path)

def generate_vibrant_html(headline, text, cta, bg_image_path):
    """
    Generates HTML exactly matching the style in generated_html/test_ad.html
    """
    bg_url = f"file://{bg_image_path}"
    
    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1200, height=628, initial-scale=1.0">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Lato:wght@300;400;700&display=swap');

        body {{
            margin: 0;
            padding: 0;
            width: 1200px;
            height: 628px;
            font-family: 'Lato', sans-serif;
            background-color: #f4f4f4;
            display: flex;
            overflow: hidden;
        }}

        .ad-container {{
            position: relative;
            width: 1200px;
            height: 628px;
            background-image: url('{bg_url}');
            background-size: cover;
            background-position: center;
        }}

        /* Dark Overlay for readability */
        .overlay {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0.3) 60%, rgba(0,0,0,0) 100%);
            z-index: 1;
        }}

        .content-box {{
            position: relative;
            z-index: 2;
            width: 50%;
            height: 100%;
            padding: 60px;
            display: flex;
            flex-direction: column;
            justify_content: center;
            color: white;
            box-sizing: border-box;
        }}

        .logo {{
            font-family: 'Playfair Display', serif;
            font-size: 24px;
            font-weight: 700;
            letter-spacing: 2px;
            color: #ffffff; 
            margin-bottom: 40px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .logo-icon {{
            width: 30px; 
            height: 30px; 
            background: #4A90E2; 
            border-radius: 50%;
        }}

        h1 {{
            font-family: 'Playfair Display', serif;
            font-size: 56px;
            line-height: 1.1;
            margin: 0 0 24px 0;
            font-weight: 700;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            color: #ffffff;
        }}
        
        h1 span {{
            color: #8fd3f4;
            font-style: italic;
        }}

        p {{
            font-size: 20px;
            line-height: 1.5;
            margin: 0 0 40px 0;
            opacity: 0.9;
            max-width: 90%;
            font-weight: 300;
        }}

        .cta-button {{
            display: inline-block;
            padding: 18px 40px;
            background-color: #ffffff;
            color: #333333;
            font-family: 'Lato', sans-serif;
            font-size: 18px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            text-decoration: none;
            border-radius: 50px;
            align-self: flex-start;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            transition: all 0.3s ease;
        }}

    </style>
</head>
<body>
    <div class="ad-container">
        <div class="overlay"></div>
        
        <div class="content-box">
            <div class="logo">
                <div class="logo-icon"></div> VIBRANT LIFE
            </div>
            
            <h1>{headline}</h1>
            
            <p>{text}</p>
            
            <a href="#" class="cta-button">{cta}</a>
        </div>
    </div>
</body>
</html>
    """
    return html

def main():
    # 1. Configuration
    output_dir = "generated_ads"
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bg_filename = f"vibrant_bg_{timestamp}.png"
    bg_path = os.path.join(output_dir, bg_filename)
    final_ad_filename = f"vibrant_ad_{timestamp}.png"
    final_ad_path = os.path.join(output_dir, final_ad_filename)
    
    # 2. Generate Brand Background
    print("🎨 Generating brand background...")
    create_brand_background(1200, 628, bg_path)
    
    # 3. Define content
    headline = "Reveal Your Most <span>Vibrant Self</span>"
    text = "Experience the best scientifically proven treatments to rejuvenate your skin and body."
    cta = "Book Appointment"
    
    # 4. Render HTML/CSS
    print("📝 Generating Brand HTML/CSS...")
    html_content = generate_vibrant_html(headline, text, cta, bg_path)
    
    # 5. Capture as Image
    print("📸 Rendering final ad...")
    
    try:
        hti = Html2Image(output_path=output_dir)
        hti.screenshot(
            html_str=html_content,
            save_as=final_ad_filename,
            size=(1200, 628)
        )
        print(f"✨ Success! Vibrant Ad generated at: {final_ad_path}")
        
    except Exception as e:
        print(f"❌ Error rendering HTML: {e}")

if __name__ == "__main__":
    main()
