"""
Test email notification system.
"""
import sys
sys.path.append('/Users/ravikumar/Desktop/meta API')

from services.email_service import EmailService

def test_email():
    """Test sending an email notification."""
    print("Testing email notification system...")
    print("\nPlease enter your email credentials:")
    
    email_username = input("Gmail address: ")
    email_password = input("Gmail App Password: ")
    email_to = input("Send to (press Enter for same): ") or email_username
    
    # Create email service
    email_service = EmailService(
        smtp_host="smtp.gmail.com",
        smtp_port=587,
        username=email_username,
        password=email_password,
        from_email=email_username,
        to_email=email_to
    )
    
    # Test data
    campaign_data = {
        'campaign_name': 'Test Campaign - Nike',
        'website_url': 'https://nike.com',
        'budget': '$10/day',
        'targeting': '18+ years old',
        'status': 'ACTIVE - Test',
        'campaign_id': 'TEST123456',
        'ad_copy': '''Campaign: Nike Test
Headline: Just Do It
Text: Test ad for Nike products
CTA: Shop Now'''
    }
    
    # Send test email
    print("\nSending test email...")
    success = email_service.send_ad_confirmation(
        campaign_data=campaign_data,
        image_path="/Users/ravikumar/Desktop/ad_images/nike_latest.png"
    )
    
    if success:
        print(f"\n✅ SUCCESS! Test email sent to {email_to}")
        print("Check your inbox!")
    else:
        print("\n❌ FAILED! Check the error messages above")

if __name__ == "__main__":
    test_email()
