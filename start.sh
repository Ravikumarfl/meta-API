#!/bin/bash

# Meta Ad Campaign Automation - Quick Start Script

echo "🚀 Meta Ad Campaign Automation - Quick Start"
echo "=============================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file with your Meta API credentials before continuing!"
    echo "   Required fields:"
    echo "   - META_APP_ID"
    echo "   - META_APP_SECRET"
    echo "   - META_ACCESS_TOKEN"
    echo "   - META_AD_ACCOUNT_ID"
    echo "   - SECRET_KEY"
    echo "   - WEBHOOK_VERIFY_TOKEN"
    echo "   - WEBHOOK_SECRET"
    echo ""
    read -p "Press Enter after updating .env file..."
fi

echo "🐳 Starting Docker services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

echo ""
echo "✅ Services started!"
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "🌐 API is running at: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo "📖 ReDoc: http://localhost:8000/redoc"
echo ""
echo "📝 View logs:"
echo "   docker-compose logs -f api"
echo ""
echo "🛑 Stop services:"
echo "   docker-compose down"
echo ""
echo "✨ Happy automating!"
