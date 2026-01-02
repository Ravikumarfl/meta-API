# Meta API Access Blocked - Troubleshooting Guide

## Error Details
```
API access blocked.
OAuthException, Code: 200
```

## Possible Causes & Solutions

### 1. Access Token Expired ⏰

**Check token expiration:**
```bash
curl -X GET "https://graph.facebook.com/debug_token?input_token=YOUR_ACCESS_TOKEN&access_token=YOUR_ACCESS_TOKEN"
```

**Solution: Generate new long-lived token**

1. Go to: https://developers.facebook.com/tools/explorer/
2. Select your app
3. Click "Get Token" → "Get User Access Token"
4. Select permissions:
   - `ads_management`
   - `ads_read`
   - `business_management`
5. Click "Generate Access Token"
6. Exchange for long-lived token:

```bash
curl -X GET "https://graph.facebook.com/v19.0/oauth/access_token?grant_type=fb_exchange_token&client_id=YOUR_APP_ID&client_secret=YOUR_APP_SECRET&fb_exchange_token=SHORT_LIVED_TOKEN"
```

7. Update `.env` file with new token

### 2. App Not Approved for Ads API 🚫

**Check app status:**
1. Go to: https://developers.facebook.com/apps/
2. Select your app
3. Check "App Review" → "Permissions and Features"
4. Ensure `ads_management` is approved

**If not approved:**
- Submit for review
- OR use your personal ad account in development mode

### 3. Ad Account Restrictions 🔒

**Check ad account status:**
1. Go to: https://business.facebook.com/adsmanager
2. Check for any warnings or restrictions
3. Verify account is active and in good standing

**Common issues:**
- Payment method issues
- Policy violations
- Account verification needed

### 4. App in Development Mode 🔧

**If app is in development mode:**
- Can only access your own ad accounts
- Limited to test accounts
- Need to add users as "Testers" or "Developers"

**Solution:**
1. Go to: https://developers.facebook.com/apps/
2. Your App → Roles → Add Testers/Developers
3. OR switch app to "Live" mode (requires review)

### 5. Wrong Ad Account ID ❌

**Verify your ad account ID:**
```bash
# Check your ad accounts
curl -X GET "https://graph.facebook.com/v19.0/me/adaccounts?access_token=YOUR_ACCESS_TOKEN"
```

**Update .env if needed:**
```
META_AD_ACCOUNT_ID=act_XXXXXXXXXX
```

## Quick Fix Steps

### Step 1: Generate New Access Token

```bash
# 1. Go to Graph API Explorer
https://developers.facebook.com/tools/explorer/

# 2. Get new token with permissions:
- ads_management
- ads_read  
- business_management

# 3. Test the token
curl -X GET "https://graph.facebook.com/v19.0/me?access_token=NEW_TOKEN"
```

### Step 2: Update .env File

```bash
cd "/Users/ravikumar/Desktop/meta API"
nano .env

# Update these lines:
META_ACCESS_TOKEN=your_new_long_lived_token_here
META_AD_ACCOUNT_ID=act_912072824478509  # Verify this is correct
```

### Step 3: Restart API

```bash
docker-compose restart api
```

### Step 4: Test

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "create ad for nike.com"}]}'
```

## Alternative: Use Meta Business Suite

If API continues to have issues, you can:

1. **Create ads manually** in Meta Ads Manager
2. **Use the system for:**
   - Ad copy generation (AI-powered)
   - Image creation
   - Market research
3. **Copy the generated content** to Meta Ads Manager manually

## Check Current Token Status

```bash
# Run this to check your current token
docker exec meta_ads_api python3 -c "
import os
import requests
token = os.getenv('META_ACCESS_TOKEN')
response = requests.get(f'https://graph.facebook.com/debug_token?input_token={token}&access_token={token}')
print(response.json())
"
```

## Need Help?

1. **Check Meta Developer Console:** https://developers.facebook.com/apps/
2. **Check Ad Account:** https://business.facebook.com/adsmanager
3. **Review App Permissions:** Ensure ads_management is approved
4. **Verify Token:** Use Graph API Explorer to test

## Current Error Analysis

Your error shows:
- **Ad Account:** act_912072824478509
- **Error Code:** 200 (OAuthException)
- **Issue:** API access blocked

**Most likely cause:** Access token expired or insufficient permissions

**Recommended action:** Generate new long-lived access token with proper permissions
