#!/bin/bash

# CodeSage Quick Start Script

echo "🧙‍♂️ CodeSage - AI-Powered Code Review Tool"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Creating from template..."
    cp .env.example .env
    echo "✅ Created .env file. Please edit it with your API keys:"
    echo "   - GITHUB_TOKEN"
    echo "   - ANTHROPIC_API_KEY"
    echo "   - WEBHOOK_SECRET"
    echo ""
    echo "Run this script again after adding your credentials."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Starting CodeSage..."
echo "   Dashboard will be available at: http://localhost:8000"
echo ""

# Run the application
python -m app.main
