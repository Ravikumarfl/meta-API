#!/usr/bin/env python3
"""
Test Facebook API credentials for Ravi Vibrant Ad Account
Run this after updating .env file to verify your credentials work
"""

import os
from dotenv import load_dotenv
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount

# Load environment variables
load_dotenv()

def test_facebook_credentials():
    """Test if Facebook API credentials are valid."""
    
    print("\n🔍 Testing Facebook API Credentials...\n")
    
    # Get credentials from .env
    app_id = os.getenv('FACEBOOK_APP_ID')
    app_secret = os.getenv('FACEBOOK_APP_SECRET')
    access_token = os.getenv('FACEBOOK_ACCESS_TOKEN')
    ad_account_id = os.getenv('FACEBOOK_AD_ACCOUNT_ID')
    page_id = os.getenv('FACEBOOK_PAGE_ID')
    
    # Check if credentials exist
    print("📋 Checking credentials...")
    credentials = {
        'App ID': app_id,
        'App Secret': app_secret[:10] + '...' if app_secret and len(app_secret) > 10 else app_secret,
        'Access Token': access_token[:20] + '...' if access_token and len(access_token) > 20 else access_token,
        'Ad Account ID': ad_account_id,
        'Page ID': page_id
    }
    
    for key, value in credentials.items():
        if value and value != 'your_facebook_app_id' and value != 'your_facebook_app_secret' and value != 'your_facebook_access_token' and value != 'your_page_id_here':
            print(f"  ✅ {key}: {value}")
        else:
            print(f"  ❌ {key}: NOT SET")
            return False
    
    # Initialize API
    print("\n🔌 Initializing Facebook API...")
    try:
        FacebookAdsApi.init(
            app_id=app_id,
            app_secret=app_secret,
            access_token=access_token
        )
        print("  ✅ API initialized successfully")
    except Exception as e:
        print(f"  ❌ Failed to initialize API: {str(e)}")
        return False
    
    # Test ad account access
    print("\n📊 Testing Ad Account access...")
    try:
        ad_account = AdAccount(f'act_{ad_account_id}')
        account_info = ad_account.api_get(fields=['name', 'account_status', 'currency'])
        
        print(f"  ✅ Ad Account Name: {account_info.get('name', 'N/A')}")
        print(f"  ✅ Account Status: {account_info.get('account_status', 'N/A')}")
        print(f"  ✅ Currency: {account_info.get('currency', 'N/A')}")
        
    except Exception as e:
        print(f"  ❌ Failed to access ad account: {str(e)}")
        print("\n💡 Possible issues:")
        print("  - Access token expired or invalid")
        print("  - Missing permissions (ads_management, ads_read)")
        print("  - Ad Account ID is incorrect")
        return False
    
    # Test campaigns access
    print("\n📈 Testing Campaigns access...")
    try:
        campaigns = ad_account.get_campaigns(fields=['name', 'status'])
        campaign_count = len(list(campaigns))
        print(f"  ✅ Found {campaign_count} existing campaigns")
        
    except Exception as e:
        print(f"  ⚠️  Could not fetch campaigns: {str(e)}")
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("="*60)
    print("\n🚀 Your agent is ready to create Facebook ads!")
    print(f"\n📍 Ads will be created in account: {ad_account_id}")
    print(f"🔗 View at: https://adsmanager.facebook.com/adsmanager/manage/campaigns?act={ad_account_id}")
    print("\n💡 To create an ad, use:")
    print('   curl -X POST http://localhost:8002/api/agent/chat \\')
    print('     -H "Content-Type: application/json" \\')
    print('     -d \'{"message": "Create a Facebook ad campaign for https://yourwebsite.com/"}\'')
    print()
    
    return True


if __name__ == "__main__":
    try:
        success = test_facebook_credentials()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        exit(1)
