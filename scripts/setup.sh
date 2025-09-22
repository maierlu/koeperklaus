#!/bin/bash

# Setup script for Koerperklaus AI Training App

echo "🏃‍♂️ Setting up Koerperklaus AI Training App..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "📄 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your credentials before starting!"
    exit 1
fi

# Create data directories with proper permissions
echo "📁 Creating data directories..."
mkdir -p data/garmindb data/n8n data/config
chmod 755 data/garmindb data/n8n data/config

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your Garmin credentials and API keys"
echo "2. Run: docker-compose up -d"
echo "3. Access n8n at: http://localhost:5678"