"""
Email notification service for ad campaign confirmations.
Sends emails with ad images and campaign details after posting to Meta.
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, Any, Optional
from loguru import logger
import os
from pathlib import Path


class EmailService:
    """Send email notifications for ad campaigns."""
    
    def __init__(
        self,
        smtp_host: str = "smtp.gmail.com",
        smtp_port: int = 587,
        username: str = "",
        password: str = "",
        from_email: str = "",
        to_email: str = ""
    ):
        """
        Initialize email service.
        
        Args:
            smtp_host: SMTP server host
            smtp_port: SMTP server port
            username: Email username
            password: Email password (app password for Gmail)
            from_email: Sender email address
            to_email: Recipient email address
        """
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.from_email = from_email or username
        self.to_email = to_email
        self.enabled = bool(username and password and to_email)
        
        if not self.enabled:
            logger.warning("Email service not configured - notifications disabled")
    
    def send_ad_confirmation(
        self,
        campaign_data: Dict[str, Any],
        image_path: Optional[str] = None
    ) -> bool:
        """
        Send ad campaign confirmation email.
        
        Args:
            campaign_data: Campaign details from ad creator
            image_path: Path to ad image file
            
        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.enabled:
            logger.info("Email notifications disabled - skipping")
            return False
        
        try:
            # Create message
            msg = MIMEMultipart('related')
            msg['From'] = self.from_email
            msg['To'] = self.to_email
            msg['Subject'] = f"✅ Ad Campaign Posted - {campaign_data.get('campaign_name', 'New Campaign')}"
            
            # Create HTML body
            html_body = self._create_html_email(campaign_data)
            msg.attach(MIMEText(html_body, 'html'))
            
            # Attach image if provided
            if image_path and os.path.exists(image_path):
                with open(image_path, 'rb') as f:
                    img_data = f.read()
                
                # Attach as inline image
                image = MIMEImage(img_data, name=os.path.basename(image_path))
                image.add_header('Content-ID', '<ad_image>')
                image.add_header('Content-Disposition', 'inline', filename=os.path.basename(image_path))
                msg.attach(image)
                
                # Also attach as downloadable file
                attachment = MIMEBase('application', 'octet-stream')
                attachment.set_payload(img_data)
                encoders.encode_base64(attachment)
                attachment.add_header(
                    'Content-Disposition',
                    f'attachment; filename={os.path.basename(image_path)}'
                )
                msg.attach(attachment)
                
                logger.info(f"Attached image: {image_path}")
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {self.to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
    
    def _create_html_email(self, campaign_data: Dict[str, Any]) -> str:
        """Create HTML email body."""
        campaign_name = campaign_data.get('campaign_name', 'N/A')
        website_url = campaign_data.get('website_url', 'N/A')
        budget = campaign_data.get('budget', 'N/A')
        targeting = campaign_data.get('targeting', 'N/A')
        status = campaign_data.get('status', 'N/A')
        ad_copy = campaign_data.get('ad_copy', 'N/A')
        campaign_id = campaign_data.get('campaign_id', 'N/A')
        
        # Parse ad copy if it's a string
        headline = "N/A"
        text = "N/A"
        cta = "N/A"
        
        if isinstance(ad_copy, str):
            lines = ad_copy.split('\n')
            for line in lines:
                if line.startswith('Headline:'):
                    headline = line.replace('Headline:', '').strip()
                elif line.startswith('Text:'):
                    text = line.replace('Text:', '').strip()
                elif line.startswith('CTA:'):
                    cta = line.replace('CTA:', '').strip()
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px 10px 0 0;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .content {{
            background: #fff;
            padding: 30px;
            border: 1px solid #e0e0e0;
            border-top: none;
        }}
        .ad-image {{
            max-width: 100%;
            height: auto;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            margin: 20px 0;
            display: block;
        }}
        .section {{
            background: #f8f9fa;
            padding: 20px;
            margin: 20px 0;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        .section h2 {{
            margin-top: 0;
            color: #667eea;
            font-size: 18px;
        }}
        .detail-row {{
            display: flex;
            padding: 10px 0;
            border-bottom: 1px solid #e0e0e0;
        }}
        .detail-row:last-child {{
            border-bottom: none;
        }}
        .detail-label {{
            font-weight: bold;
            min-width: 120px;
            color: #666;
        }}
        .detail-value {{
            flex: 1;
            color: #333;
        }}
        .cta-button {{
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 12px 30px;
            text-decoration: none;
            border-radius: 5px;
            margin: 20px 0;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            color: #999;
            font-size: 12px;
            border-top: 1px solid #e0e0e0;
            margin-top: 30px;
        }}
        .success-badge {{
            background: #10b981;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            display: inline-block;
            font-size: 14px;
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>✅ Ad Campaign Posted Successfully!</h1>
        <div class="success-badge">Live on Meta</div>
    </div>
    
    <div class="content">
        <h2 style="color: #333; margin-top: 0;">{campaign_name}</h2>
        
        <img src="cid:ad_image" class="ad-image" alt="Ad Image">
        
        <div class="section">
            <h2>📊 Campaign Details</h2>
            <div class="detail-row">
                <div class="detail-label">🌐 Website:</div>
                <div class="detail-value">{website_url}</div>
            </div>
            <div class="detail-row">
                <div class="detail-label">💰 Budget:</div>
                <div class="detail-value">{budget}</div>
            </div>
            <div class="detail-row">
                <div class="detail-label">🎯 Targeting:</div>
                <div class="detail-value">{targeting}</div>
            </div>
            <div class="detail-row">
                <div class="detail-label">📈 Status:</div>
                <div class="detail-value"><strong>{status}</strong></div>
            </div>
            <div class="detail-row">
                <div class="detail-label">🆔 Campaign ID:</div>
                <div class="detail-value"><code>{campaign_id}</code></div>
            </div>
        </div>
        
        <div class="section">
            <h2>✍️ Ad Copy</h2>
            <div class="detail-row">
                <div class="detail-label">Headline:</div>
                <div class="detail-value"><strong>{headline}</strong></div>
            </div>
            <div class="detail-row">
                <div class="detail-label">Text:</div>
                <div class="detail-value">{text}</div>
            </div>
            <div class="detail-row">
                <div class="detail-label">CTA:</div>
                <div class="detail-value"><strong>{cta}</strong></div>
            </div>
        </div>
        
        <div class="section">
            <h2>🚀 Next Steps</h2>
            <ol>
                <li>Review the ad image above</li>
                <li>Configure ad set in Meta Ads Manager</li>
                <li>Add targeting and placement options</li>
                <li>Monitor campaign performance</li>
            </ol>
        </div>
        
        <center>
            <a href="https://business.facebook.com/adsmanager/" class="cta-button">
                Open Meta Ads Manager →
            </a>
        </center>
    </div>
    
    <div class="footer">
        <p>Powered by <strong>Fortyva AI</strong></p>
        <p>This is an automated notification from your AI Ad Creation System</p>
    </div>
</body>
</html>
"""
        return html


# Singleton instance
_email_service = None

def get_email_service() -> EmailService:
    """Get or create email service instance from environment variables."""
    global _email_service
    if _email_service is None:
        _email_service = EmailService(
            smtp_host=os.getenv('EMAIL_HOST', 'smtp.gmail.com'),
            smtp_port=int(os.getenv('EMAIL_PORT', '587')),
            username=os.getenv('EMAIL_USERNAME', ''),
            password=os.getenv('EMAIL_PASSWORD', ''),
            from_email=os.getenv('EMAIL_FROM', ''),
            to_email=os.getenv('EMAIL_TO', '')
        )
    return _email_service
