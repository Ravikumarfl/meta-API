import os
from PIL import Image, ImageDraw
from html2image import Html2Image
import datetime

def create_vibrant_gradient(width, height, start_color, end_color, output_path):
    """
    Generates a gradient image using Pillow (inbuilt-ish python library).
    """
    base = Image.new('RGB', (width, height), start_color)
    top = Image.new('RGB', (width, height), end_color)
    mask = Image.new('L', (width, height))
    mask_data = []
    
    for y in range(height):
        # Linear gradient
        mask_data.extend([int(255 * (y / height))] * width)
        
    mask.putdata(mask_data)
    base.paste(top, (0, 0), mask)
    
    # Save the generated background
    base.save(output_path)
    print(f"✅ Generated background image: {output_path}")
    return os.path.abspath(output_path)

def generate_ad_html(headline, subtext, cta_text, bg_image_path):
    """
    Creates the HTML/CSS content for the ad.
    """
    # Use absolute path for the image to ensure html2image finds it
    bg_url = f"file://{bg_image_path}"
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;700;900&display=swap');
            
            body {{
                margin: 0;
                padding: 0;
                font-family: 'Montserrat', sans-serif;
                width: 1200px;
                height: 628px;
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            
            .ad-container {{
                width: 1200px;
                height: 628px;
                background-image: url('{bg_url}');
                background-size: cover;
                background-position: center;
                position: relative;
                display: flex;
                flex-direction: column;
                justify-content: center;
                padding-left: 80px;
                box-sizing: border-box;
                overflow: hidden;
            }}
            
            /* Glassmorphism card */
            .content-card {{
                background: rgba(255, 255, 255, 0.15);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.2);
                padding: 50px;
                border-radius: 20px;
                max-width: 600px;
                box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
                animation: float 6s ease-in-out infinite;
            }}
            
            @keyframes float {{
                0% {{ transform: translatey(0px); }}
                50% {{ transform: translatey(-10px); }}
                100% {{ transform: translatey(0px); }}
            }}

            h1 {{
                color: #ffffff;
                font-size: 64px;
                margin: 0 0 20px 0;
                line-height: 1.1;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
                font-weight: 900;
                text-transform: uppercase;
                letter-spacing: -1px;
            }}
            
            p {{
                color: #f0f0f0;
                font-size: 24px;
                margin: 0 0 40px 0;
                line-height: 1.5;
                font-weight: 400;
            }}
            
            .cta-button {{
                display: inline-block;
                background: #ffffff;
                color: #333;
                padding: 18px 45px;
                font-size: 20px;
                font-weight: 700;
                text-decoration: none;
                border-radius: 50px;
                text-transform: uppercase;
                letter-spacing: 1px;
                transition: transform 0.2s;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            }}
            
            .badge {{
                position: absolute;
                top: 40px;
                right: 40px;
                background: #ff4757;
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 16px;
                box-shadow: 0 4px 10px rgba(0,0,0,0.2);
            }}
            
        </style>
    </head>
    <body>
        <div class="ad-container">
            <div class="badge">NEW RELEASE</div>
            <div class="content-card">
                <h1>{headline}</h1>
                <p>{subtext}</p>
                <a href="#" class="cta-button">{cta_text}</a>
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
    bg_filename = f"gradient_bg_{timestamp}.png"
    bg_path = os.path.join(output_dir, bg_filename)
    final_ad_filename = f"final_ad_{timestamp}.png"
    final_ad_path = os.path.join(output_dir, final_ad_filename)
    
    # 2. Generate Image Asset (Python/Pillow)
    print("🎨 Generating background asset...")
    # Vibrant Purple to Blue gradient
    create_vibrant_gradient(1200, 628, (108, 29, 155), (29, 185, 219), bg_path)
    
    # 3. Define content
    headline = "Future of Marketing"
    subtext = "Experience the power of AI-driven campaigns. Create stunning visuals in seconds."
    cta_text = "Get Started Now"
    
    # 4. Render HTML/CSS
    print("📝 Generating HTML/CSS...")
    html_content = generate_ad_html(headline, subtext, cta_text, bg_path)
    
    # 5. Capture as Image (html2image)
    print("📸 Information rendering ad...")
    
    try:
        hti = Html2Image(output_path=output_dir)
        # Optional: set browser flags if needed (e.g. for headless environments)
        # hti.browser_executable = '/path/to/chrome' 
        
        hti.screenshot(
            html_str=html_content,
            save_as=final_ad_filename,
            size=(1200, 628)
        )
        
        print(f"✨ Success! Ad generated at: {final_ad_path}")
        
    except Exception as e:
        print(f"❌ Error rendering HTML: {e}")
        print("Ensure you have a browser (Chrome/Edge) installed.")

if __name__ == "__main__":
    main()
