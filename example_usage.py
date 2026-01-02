#!/usr/bin/env python3
"""
Example script demonstrating Meta Ad Campaign Automation API usage.
This script shows how to create a complete campaign workflow.
"""

import requests
import json
import time
from datetime import datetime, timedelta

# API Base URL
BASE_URL = "http://localhost:8000"

def print_response(title, response):
    """Pretty print API response."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    if response.status_code < 400:
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error: {response.text}")
    print()

def main():
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║  Meta Ad Campaign Automation - Example Workflow         ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # 1. Health Check
    print("1️⃣  Checking API health...")
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)
    
    if response.status_code != 200:
        print("❌ API is not running. Please start the server first.")
        return
    
    # 2. Create Campaign
    print("2️⃣  Creating a new campaign...")
    campaign_data = {
        "name": f"Test Campaign - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "objective": "OUTCOME_TRAFFIC",
        "daily_budget": 50.0,
        "buying_type": "AUCTION",
        "created_by": "api_example_script"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/campaigns/",
        json=campaign_data
    )
    print_response("Create Campaign", response)
    
    if response.status_code != 201:
        print("❌ Failed to create campaign")
        return
    
    campaign = response.json()
    campaign_id = campaign['id']
    print(f"✅ Campaign created with ID: {campaign_id}")
    
    # 3. Get Campaign Details
    print("3️⃣  Fetching campaign details...")
    response = requests.get(f"{BASE_URL}/api/campaigns/{campaign_id}")
    print_response("Campaign Details", response)
    
    # 4. Create Ad Set
    print("4️⃣  Creating an ad set...")
    adset_data = {
        "campaign_id": campaign_id,
        "name": "US Audience - Age 25-45",
        "daily_budget": 25.0,
        "optimization_goal": "LINK_CLICKS",
        "billing_event": "IMPRESSIONS",
        "targeting": {
            "geo_locations": {
                "countries": ["US"]
            },
            "age_min": 25,
            "age_max": 45,
            "genders": [1, 2]  # All genders
        }
    }
    
    response = requests.post(
        f"{BASE_URL}/api/adsets/",
        json=adset_data
    )
    print_response("Create Ad Set", response)
    
    if response.status_code == 201:
        adset = response.json()
        adset_id = adset['id']
        print(f"✅ Ad Set created with ID: {adset_id}")
    
    # 5. List All Campaigns
    print("5️⃣  Listing all campaigns...")
    response = requests.get(f"{BASE_URL}/api/campaigns/")
    print_response("List Campaigns", response)
    
    # 6. List Ad Sets for Campaign
    print("6️⃣  Listing ad sets for campaign...")
    response = requests.get(f"{BASE_URL}/api/adsets/?campaign_id={campaign_id}")
    print_response("List Ad Sets", response)
    
    # 7. Update Campaign
    print("7️⃣  Updating campaign...")
    update_data = {
        "name": f"Updated Test Campaign - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "daily_budget": 75.0
    }
    
    response = requests.put(
        f"{BASE_URL}/api/campaigns/{campaign_id}",
        json=update_data
    )
    print_response("Update Campaign", response)
    
    # 8. Publishing to Meta (will fail without real credentials)
    print("8️⃣  Attempting to publish to Meta...")
    print("⚠️  This will fail without valid Meta API credentials in .env")
    response = requests.post(f"{BASE_URL}/api/campaigns/{campaign_id}/publish")
    print_response("Publish Campaign", response)
    
    if response.status_code == 200:
        print("✅ Campaign published to Meta!")
        print("   You can now view it in Meta Ads Manager")
        
        # If published, try to get performance
        print("\n9️⃣  Fetching performance metrics...")
        time.sleep(2)  # Wait a bit for Meta to process
        response = requests.post(
            f"{BASE_URL}/api/campaigns/{campaign_id}/sync-performance"
        )
        print_response("Sync Performance", response)
    else:
        print("ℹ️  Campaign created locally but not published to Meta")
        print("   Configure Meta API credentials in .env to publish")
    
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║  Workflow Complete!                                      ║
    ╚══════════════════════════════════════════════════════════╝
    
    📚 Next Steps:
    
    1. Configure Meta API credentials in .env file
    2. Restart the API: docker-compose restart api
    3. Run this script again to publish to Meta
    4. View your campaigns at: http://localhost:8000/docs
    5. Check Meta Ads Manager to see your live campaigns
    
    💡 Tips:
    - Use the Swagger UI at /docs for interactive testing
    - Check logs: docker-compose logs -f api
    - Monitor Celery tasks: docker-compose logs -f celery_worker
    """)

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("""
        ❌ Connection Error!
        
        The API server is not running. Please start it first:
        
        1. Using Docker:
           docker-compose up -d
        
        2. Or using the quick start script:
           ./start.sh
        
        Then run this script again.
        """)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
