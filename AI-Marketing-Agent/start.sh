#!/bin/bash

echo "🤖 AI Marketing Agent - Quick Start"
echo "===================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created!"
    echo ""
    echo "⚠️  IMPORTANT: You need to add your OpenAI API key to the .env file"
    echo "   Edit .env and set: OPENAI_API_KEY=sk-your-key-here"
    echo ""
    echo "   Get your API key from: https://platform.openai.com/api-keys"
    echo ""
    read -p "Press Enter after you've added your API key..."
fi

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created!"
fi

# Activate venv and install dependencies
echo "📥 Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1

echo ""
echo "✅ Setup complete!"
echo ""
echo "Choose an option:"
echo "1) Run interactive chat with agent"
echo "2) Run demo scenarios"
echo "3) Start API server"
echo ""
read -p "Enter choice (1-3): " choice

case $choice in
    1)
        echo ""
        echo "🚀 Starting interactive chat..."
        python3 test_agent.py --interactive
        ;;
    2)
        echo ""
        echo "🚀 Running demo scenarios..."
        python3 test_agent.py
        ;;
    3)
        echo ""
        echo "🚀 Starting API server..."
        echo "   API will be available at: http://localhost:8000"
        echo "   API Docs: http://localhost:8000/docs"
        python3 main.py
        ;;
    *)
        echo "Invalid choice"
        ;;
esac
