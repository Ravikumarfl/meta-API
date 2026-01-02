# Meta Ad Campaign Automation Backend

A comprehensive Python FastAPI backend for automating Meta (Facebook/Instagram) ad campaigns in real-time using the Meta Marketing API.

## Features

- 🚀 **Real-time Campaign Management**: Create, update, and monitor Meta ad campaigns
- 📊 **Performance Tracking**: Automatic syncing of campaign metrics (impressions, clicks, conversions, spend)
- 🔄 **Automated Optimization**: Auto-pause underperforming campaigns based on configurable thresholds
- 🪝 **Webhook Support**: Real-time updates from Meta via webhooks
- 📈 **Comprehensive API**: RESTful endpoints for campaigns, ad sets, creatives, and performance data
- ⚡ **Background Tasks**: Celery-based async processing for performance syncing
- 🐳 **Docker Ready**: Complete Docker Compose setup for easy deployment

## Architecture

```
meta-api/
├── config/              # Application configuration
├── database/            # Database setup and connection
├── models/              # SQLAlchemy models
├── services/            # Business logic and Meta API integration
├── routes/              # FastAPI route handlers
├── schemas/             # Pydantic schemas for validation
├── utils/               # Utilities (logging, etc.)
├── tasks.py             # Celery background tasks
├── main.py              # FastAPI application
└── docker-compose.yml   # Docker orchestration
```

## Prerequisites

1. **Meta Business Account** with access to Meta Marketing API
2. **Meta App** with Marketing API permissions
3. **Access Token** with the following permissions:
   - `ads_management`
   - `ads_read`
   - `business_management`
4. **Ad Account ID** (format: `act_XXXXXXXXXX`)

### Getting Meta API Credentials

1. Go to [Meta for Developers](https://developers.facebook.com/)
2. Create a new app or use an existing one
3. Add "Marketing API" product to your app
4. Generate a long-lived access token
5. Get your Ad Account ID from Meta Ads Manager

## Installation

### Option 1: Docker (Recommended)

1. **Clone and navigate to the project:**
   ```bash
   cd "/Users/ravikumar/Desktop/meta API"
   ```

2. **Copy environment template:**
   ```bash
   cp .env.example .env
   ```

3. **Edit `.env` file with your Meta API credentials:**
   ```bash
   nano .env
   ```
   
   Update these required fields:
   ```
   META_APP_ID=your_meta_app_id
   META_APP_SECRET=your_meta_app_secret
   META_ACCESS_TOKEN=your_long_lived_access_token
   META_AD_ACCOUNT_ID=act_your_ad_account_id
   SECRET_KEY=your_random_secret_key
   WEBHOOK_VERIFY_TOKEN=your_webhook_verify_token
   WEBHOOK_SECRET=your_webhook_secret
   ```

4. **Start all services:**
   ```bash
   docker-compose up -d
   ```

5. **Check logs:**
   ```bash
   docker-compose logs -f api
   ```

### Option 2: Local Development

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up PostgreSQL and Redis** (or use Docker for just these services):
   ```bash
   docker-compose up -d postgres redis
   ```

4. **Copy and configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

5. **Run the application:**
   ```bash
   python main.py
   ```

6. **Run Celery worker (in separate terminal):**
   ```bash
   celery -A tasks worker --loglevel=info
   ```

7. **Run Celery beat (in separate terminal):**
   ```bash
   celery -A tasks beat --loglevel=info
   ```

## API Documentation

Once running, access the interactive API documentation at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Campaigns

- `POST /api/campaigns/` - Create a new campaign (draft)
- `POST /api/campaigns/{id}/publish` - Publish campaign to Meta
- `GET /api/campaigns/` - List all campaigns
- `GET /api/campaigns/{id}` - Get campaign details
- `PUT /api/campaigns/{id}` - Update campaign
- `DELETE /api/campaigns/{id}` - Delete campaign
- `POST /api/campaigns/{id}/sync` - Sync campaign from Meta
- `GET /api/campaigns/{id}/performance` - Get performance metrics
- `POST /api/campaigns/{id}/sync-performance` - Sync performance from Meta

#### Ad Sets

- `POST /api/adsets/` - Create a new ad set
- `POST /api/adsets/{id}/publish` - Publish ad set to Meta
- `GET /api/adsets/` - List ad sets
- `GET /api/adsets/{id}` - Get ad set details
- `PUT /api/adsets/{id}` - Update ad set

#### Webhooks

- `GET /api/webhooks/meta` - Webhook verification
- `POST /api/webhooks/meta` - Receive Meta updates

## Usage Examples

### 1. Create a Campaign

```bash
curl -X POST "http://localhost:8000/api/campaigns/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Summer Sale 2024",
    "objective": "CONVERSIONS",
    "daily_budget": 50.0,
    "buying_type": "AUCTION"
  }'
```

### 2. Publish Campaign to Meta

```bash
curl -X POST "http://localhost:8000/api/campaigns/1/publish"
```

### 3. Create an Ad Set

```bash
curl -X POST "http://localhost:8000/api/adsets/" \
  -H "Content-Type: application/json" \
  -d '{
    "campaign_id": 1,
    "name": "US Audience 25-45",
    "daily_budget": 25.0,
    "optimization_goal": "CONVERSIONS",
    "targeting": {
      "geo_locations": {"countries": ["US"]},
      "age_min": 25,
      "age_max": 45
    }
  }'
```

### 4. Get Campaign Performance

```bash
curl "http://localhost:8000/api/campaigns/1/performance?days=7"
```

## Real-time Features

### Automated Performance Syncing

The system automatically syncs performance metrics every 5 minutes (configurable) using Celery Beat:

- Impressions, reach, frequency
- Clicks, CTR, unique clicks
- Spend, CPC, CPM, CPA
- Conversions and conversion rate

### Automated Optimization

Configure thresholds in `.env`:

```env
AUTO_PAUSE_THRESHOLD_CPA=100.0
AUTO_PAUSE_THRESHOLD_CTR=0.5
ENABLE_AUTO_OPTIMIZATION=True
```

The system will automatically pause campaigns that exceed CPA threshold or fall below CTR threshold.

### Webhooks

Set up webhooks in Meta App Dashboard to receive real-time updates:

1. Go to your Meta App → Webhooks
2. Subscribe to `ad_account` events
3. Set callback URL: `https://your-domain.com/api/webhooks/meta`
4. Set verify token from your `.env` file

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `META_APP_ID` | Meta App ID | Yes |
| `META_APP_SECRET` | Meta App Secret | Yes |
| `META_ACCESS_TOKEN` | Long-lived access token | Yes |
| `META_AD_ACCOUNT_ID` | Ad Account ID (act_XXX) | Yes |
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `REDIS_URL` | Redis connection string | Yes |
| `SECRET_KEY` | Application secret key | Yes |
| `WEBHOOK_VERIFY_TOKEN` | Webhook verification token | Yes |
| `WEBHOOK_SECRET` | Webhook signature secret | Yes |
| `PERFORMANCE_SYNC_INTERVAL` | Sync interval in seconds | No (default: 300) |
| `AUTO_PAUSE_THRESHOLD_CPA` | Max CPA before auto-pause | No (default: 100.0) |
| `AUTO_PAUSE_THRESHOLD_CTR` | Min CTR before auto-pause | No (default: 0.5) |

## Database Schema

The system uses PostgreSQL with the following main tables:

- **campaigns**: Campaign metadata and settings
- **adsets**: Ad set configurations and targeting
- **creatives**: Ad creatives with media
- **ads**: Individual ads linking ad sets and creatives
- **performance_metrics**: Time-series performance data

## Monitoring & Logging

Logs are stored in:
- Console output (with colors)
- `logs/app.log` (rotated, compressed)

Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

## Troubleshooting

### Meta API Errors

1. **Invalid Access Token**: Regenerate a long-lived token
2. **Rate Limiting**: The system has built-in retry logic with exponential backoff
3. **Permissions Error**: Ensure your app has Marketing API permissions

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View PostgreSQL logs
docker-compose logs postgres
```

### Celery Tasks Not Running

```bash
# Check Celery worker status
docker-compose logs celery_worker

# Check Celery beat status
docker-compose logs celery_beat
```

## Development

### Running Tests

```bash
pytest
```

### Code Structure

- **Models**: SQLAlchemy ORM models in `models/`
- **Services**: Business logic separated from routes
- **Schemas**: Pydantic models for validation
- **Routes**: FastAPI route handlers
- **Tasks**: Celery background tasks

## Production Deployment

1. **Set `DEBUG=False`** in production
2. **Use strong `SECRET_KEY`**
3. **Configure CORS** appropriately in `main.py`
4. **Use HTTPS** for webhook endpoints
5. **Set up monitoring** (e.g., Sentry, Datadog)
6. **Use managed PostgreSQL** (e.g., AWS RDS, Google Cloud SQL)
7. **Use managed Redis** (e.g., AWS ElastiCache, Redis Cloud)

## Security Best Practices

- Never commit `.env` file
- Rotate access tokens regularly
- Use environment-specific credentials
- Implement rate limiting
- Add authentication to API endpoints
- Validate webhook signatures

## Support & Resources

- [Meta Marketing API Documentation](https://developers.facebook.com/docs/marketing-apis)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Celery Documentation](https://docs.celeryproject.org/)

## License

MIT License - feel free to use this for your projects!

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
