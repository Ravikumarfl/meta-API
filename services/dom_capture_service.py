import os
from typing import Dict, Any, Optional
from loguru import logger

class DomCaptureService:
    """
    Service to generate high-quality HTML/CSS templates for ad image generation.
    Compatible with 'domcapture' or 'html2image' workflows.
    """
    
    def __init__(self):
        self.output_dir = "generated_html"
        os.makedirs(self.output_dir, exist_ok=True)
        
    def generate_html_ad(self, content: Dict[str, Any]) -> str:
        """
        Generates the full HTML/CSS string for a 'Vibrant Life' style ad.
        Matches the style defined in generate_brand_ad.py.
        
        Args:
            content: Dict containing 'headline', 'primary_text', 'cta', 'bg_image_url'
            
        Returns:
            The complete HTML string.
        """
        
        headline = content.get('headline', 'Reveal Your Most Vibrant Self')
        text = content.get('primary_text', 'Personalized treatments for your best life.')
        cta = content.get('cta', 'Book Appointment')
        bg_image = content.get('bg_image_url', '')
        
        # If bg_image is a local file path, ensure it has file:// prefix
        if bg_image and not bg_image.startswith('http') and not bg_image.startswith('file://'):
            bg_image = f"file://{bg_image}"
            
        # HTML Template matching Vibrant Life style
        html_template = f"""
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

        /* Dynamic Background Logic */
        .ad-container {{
            width: 1200px;
            height: 628px;
            position: relative;
            background-color: #1A1A1A;
            background-size: cover;
            background-position: center;
        }}

        /* If bg_image is present, use it with overlay */
        .ad-container.has-image {{
            background-image: url('{bg_image}');
        }}
        
        .ad-container.has-image::after {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            /* Dark overlay for text readability on images */
            background: linear-gradient(90deg, rgba(0,0,0,0.95) 0%, rgba(0,0,0,0.7) 60%, rgba(0,0,0,0.3) 100%);
            z-index: 1;
        }}

        /* Default Gradient if no image */
        .ad-container.default-gradient {{
            background: linear-gradient(120deg, #1A1A1A 0%, #2B32B2 100%);
        }}

        /* Subtle pattern overlay (only for gradient) */
        .ad-container.default-gradient::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-image: 
                radial-gradient(circle at 20% 50%, rgba(74, 144, 226, 0.1) 0%, transparent 25%),
                radial-gradient(circle at 80% 20%, rgba(135, 62, 255, 0.1) 0%, transparent 25%);
            z-index: 0;
        }}

        /* Content Layout */
        .content-box {{
            position: relative;
            z-index: 2;
            width: 65%; /* Increased from 50% to prevent truncation */
            height: 100%;
            padding: 80px; /* Increased padding */
            display: flex;
            flex-direction: column;
            justify_content: center;
            color: white;
            box-sizing: border-box;
        }}

        .logo {{
            font-family: 'Playfair Display', serif;
            font-size: 28px; /* Slightly larger */
            font-weight: 700;
            letter-spacing: 2px;
            color: #ffffff; 
            margin-bottom: 40px;
            display: flex;
            align-items: center;
            gap: 15px;
        }}
        
        .logo-icon {{
            width: 30px; 
            height: 30px; 
            background: #4A90E2; 
            border-radius: 50%;
            box-shadow: 0 0 10px rgba(74, 144, 226, 0.5);
        }}

        h1 {{
            font-family: 'Playfair Display', serif;
            font-size: 48px; /* Reduced from 56px to fit long headlines */
            line-height: 1.2;
            margin: 0 0 30px 0;
            font-weight: 700;
            color: #ffffff;
            text-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }}
        
        h1 span {{
            color: #8fd3f4;
            font-style: italic;
        }}

        p {{
            font-size: 22px; /* Slightly larger for readability */
            line-height: 1.6;
            margin: 0 0 50px 0;
            opacity: 0.95;
            max-width: 95%;
            font-weight: 300;
        }}
        
        /* Glassmorphism card for right side visual balance (optional, decorative) */
        .glass-element {{
            position: absolute;
            right: -50px;
            top: 50%;
            transform: translateY(-50%) rotate(-10deg);
            width: 400px;
            height: 400px;
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(10px);
            border-radius: 40px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            z-index: 1;
        }}

        .cta-button {{
            display: inline-block;
            padding: 20px 45px;
            background-color: #ffffff;
            color: #1A1A1A; /* Dark text for contrast */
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
    <div class="ad-container {'has-image' if bg_image else 'default-gradient'}">
        <div class="glass-element"></div>
        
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
        return html_template

    def save_html(self, html_content: str, filename: str) -> str:
        """Saves the HTML content to a file."""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        return filepath

    def capture_ad_image(self, html_content: str, output_filename: str) -> Optional[str]:
        """Capture HTML content as image using html2image."""
        try:
            logger.info(f"Attempting to capture HTML image: {output_filename}")
            logger.info(f"Output directory: {self.output_dir}")
            
            # Ensure output directory exists
            os.makedirs(self.output_dir, exist_ok=True)
            
            try:
                from html2image import Html2Image
            except ImportError:
                logger.error("html2image not installed. Please pip install html2image")
                return None

            hti = Html2Image(output_path=self.output_dir)
            
            # Configure specifically for Docker/Headless environment
            hti.browser_executable = '/usr/bin/chromium'
            hti.temp_path = '/tmp'
            
            # Capture to /tmp first to avoid volume/permission issues
            import shutil
            temp_filename = f"temp_{output_filename}"
            
            logger.info(f"Capturing to temp path: /tmp/{temp_filename}")
            
            # Re-initialize hti with /tmp and required flags
            logger.info(f"Capturing to CWD: {temp_filename}")
            
            # Re-initialize hti with '.' (CWD)
            custom_flags = [
                '--no-sandbox',
                '--disable-gpu',
                '--disable-dev-shm-usage',
                '--headless',
                '--hide-scrollbars',
                '--screenshot'
            ]
            
            hti = Html2Image(
                output_path='.',
                custom_flags=custom_flags
            )
            hti.browser_executable = '/usr/bin/chromium'
            hti.temp_path = '/tmp'
            
            logger.info(f"Using flags: {custom_flags}")
            
            paths = hti.screenshot(
                html_str=html_content,
                save_as=temp_filename,
                size=(1200, 628)
            )
            
            # File should now be in CWD named temp_filename
            temp_file_path = os.path.abspath(temp_filename)
            
            # Fallback: check for screenshot.png if temp_filename doesn't exist
            # (Chromium writes to screenshot.png when --screenshot flag is forced via custom_flags)
            if not os.path.exists(temp_file_path):
                default_screenshot = os.path.abspath("screenshot.png")
                logger.info(f"Target file missing, checking for default: {default_screenshot}")
                if os.path.exists(default_screenshot):
                    logger.info(f"Found {default_screenshot}, renaming to {temp_file_path}")
                    shutil.move(default_screenshot, temp_file_path)
            
            if os.path.exists(temp_file_path):
                logger.info(f"Temp file created successfully: {temp_file_path}")
                # Move to final destination
                final_path = os.path.abspath(os.path.join(self.output_dir, output_filename))
                shutil.move(temp_file_path, final_path)
                logger.info(f"Moved to: {final_path}")
                return final_path
            
            logger.warning(f"Temp file failed to create: {temp_file_path}")
            return None
            
        except Exception as e:
            logger.error(f"Error capturing HTML image: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
