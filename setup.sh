#!/bin/bash

# Ghana School SaaS - Quick Setup Script
echo "🏫 Ghana School Management SaaS - Setup Script"
echo "=============================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
required_version="3.10"

if (( $(echo "$python_version < $required_version" | bc -l) )); then
    echo "❌ Python $required_version or higher is required. You have Python $python_version"
    exit 1
fi
echo "✅ Python $python_version found"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "ℹ️  Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo "⚠️  Please edit .env file with your configuration"
    echo ""
else
    echo "ℹ️  .env file already exists"
    echo ""
fi

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p media logs staticfiles
echo "✅ Directories created"
echo ""

# Check for Firebase credentials
if [ ! -f "serviceAccountKey.json" ]; then
    echo "⚠️  WARNING: Firebase serviceAccountKey.json not found!"
    echo "   Please:"
    echo "   1. Go to Firebase Console"
    echo "   2. Project Settings > Service Accounts"
    echo "   3. Generate new private key"
    echo "   4. Save as serviceAccountKey.json in project root"
    echo ""
else
    echo "✅ Firebase credentials found"
    echo ""
fi

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput --clear
echo "✅ Static files collected"
echo ""

echo "=============================================="
echo "✅ Setup Complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Add Firebase serviceAccountKey.json to project root"
echo "3. Start Redis server: redis-server"
echo "4. Run development server: python manage.py runserver"
echo "5. In another terminal, run Celery: celery -A config worker -l info"
echo ""
echo "Access the application at: http://localhost:8000"
echo "=============================================="
