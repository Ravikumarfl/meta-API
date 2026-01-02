# Email Notification Setup Guide

## Your Email Configuration

**Recipient Email:** ravikumar.senniyappan@vibrantsystems.com ✅

## Next Steps to Enable Email Notifications

### Step 1: Get Gmail App Password

You need to generate an App Password from your Gmail account (vibrantsystems.com email).

**For Google Workspace (vibrantsystems.com):**

1. **Go to your Google Account:**
   ```
   https://myaccount.google.com/
   ```

2. **Enable 2-Step Verification** (if not already enabled):
   - Go to Security → 2-Step Verification
   - Follow the setup process

3. **Generate App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Name it: "Meta Ad System"
   - Click "Generate"
   - **Copy the 16-character password** (looks like: xxxx xxxx xxxx xxxx)

### Step 2: Update .env File

Open `/Users/ravikumar/Desktop/meta API/.env` and update these lines:

```env
EMAIL_ENABLED=true
EMAIL_USERNAME=ravikumar.senniyappan@vibrantsystems.com
EMAIL_PASSWORD=your-16-char-app-password-here
EMAIL_FROM=ravikumar.senniyappan@vibrantsystems.com
EMAIL_TO=ravikumar.senniyappan@vibrantsystems.com
```

**OR** if using a different sending email (like personal Gmail):

```env
EMAIL_ENABLED=true
EMAIL_USERNAME=your-personal-gmail@gmail.com
EMAIL_PASSWORD=your-16-char-app-password
EMAIL_FROM=your-personal-gmail@gmail.com
EMAIL_TO=ravikumar.senniyappan@vibrantsystems.com
```

### Step 3: Restart the API

```bash
cd "/Users/ravikumar/Desktop/meta API"
docker-compose restart api
```

### Step 4: Test Email Notifications

**Option 1: Test Script**
```bash
python3 test_email.py
```

**Option 2: Create a Real Ad**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "create ad for nike.com"}]}'
```

Then check your email at: ravikumar.senniyappan@vibrantsystems.com

## What You'll Receive

After each ad is posted, you'll get an email with:

✅ **Subject:** "✅ Ad Campaign Posted - [Campaign Name]"

✅ **Content:**
- Professional HTML design
- Ad image (inline preview + attachment)
- Campaign details (budget, targeting, status)
- Ad copy (headline, text, CTA)
- Campaign ID
- Direct link to Meta Ads Manager
- Next steps checklist

## Troubleshooting

### If email doesn't send:

1. **Check App Password:**
   - Make sure you copied it correctly (no spaces)
   - It should be 16 characters

2. **Check 2-Step Verification:**
   - Must be enabled to generate app passwords

3. **Check Logs:**
   ```bash
   docker-compose logs api | grep -i email
   ```

4. **Test SMTP Connection:**
   ```bash
   python3 test_email.py
   ```

### For Google Workspace Accounts:

If you're using a Google Workspace account (vibrantsystems.com), your admin might need to:
- Enable "Less secure app access" (or)
- Allow SMTP relay

**Alternative:** Use a personal Gmail account for sending, and set EMAIL_TO to your work email.

## Current Status

✅ Email recipient configured: ravikumar.senniyappan@vibrantsystems.com
⏳ Waiting for: Gmail app password
⏳ Then: Enable and test

**Ready to complete setup!**
