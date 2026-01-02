# Quick Reference Guide

## Common Commands

### Start the Application
```bash
# Using Docker (recommended)
docker-compose up -d

# Or use the quick start script
./start.sh
```

### Stop the Application
```bash
docker-compose down
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f celery_worker
```

### Access Database
```bash
docker-compose exec postgres psql -U meta_user -d meta_ads
```

### Run Migrations (if needed)
```bash
docker-compose exec api alembic upgrade head
```

## API Quick Examples

### 1. Create Campaign
```bash
curl -X POST http://localhost:8000/api/campaigns/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Campaign",
    "objective": "CONVERSIONS",
    "daily_budget": 50.0
  }'
```

### 2. Publish to Meta
```bash
curl -X POST http://localhost:8000/api/campaigns/1/publish
```

### 3. Get Performance
```bash
curl http://localhost:8000/api/campaigns/1/performance
```

## Meta Campaign Objectives

- `OUTCOME_AWARENESS` - Awareness
- `OUTCOME_ENGAGEMENT` - Engagement
- `OUTCOME_LEADS` - Leads
- `OUTCOME_SALES` - Sales
- `OUTCOME_TRAFFIC` - Traffic

## Optimization Goals

- `REACH` - Reach
- `IMPRESSIONS` - Impressions
- `LINK_CLICKS` - Link Clicks
- `OFFSITE_CONVERSIONS` - Conversions
- `LANDING_PAGE_VIEWS` - Landing Page Views

## Troubleshooting

### Issue: Database connection failed
**Solution**: Ensure PostgreSQL is running
```bash
docker-compose up -d postgres
```

### Issue: Meta API authentication failed
**Solution**: Check your access token in .env file

### Issue: Celery tasks not running
**Solution**: Check Celery worker logs
```bash
docker-compose logs celery_worker
```

## Environment Variables Quick Reference

| Variable | Example | Description |
|----------|---------|-------------|
| META_APP_ID | 123456789 | Your Meta App ID |
| META_ACCESS_TOKEN | EAABsb... | Long-lived access token |
| META_AD_ACCOUNT_ID | act_123456 | Ad account ID |
| DATABASE_URL | postgresql://... | Database connection |
| REDIS_URL | redis://... | Redis connection |
