#!/bin/bash
# Quick Setup Script for Binance Futures Trading Bot
# Run: bash setup.sh

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 Binance Futures Trading Bot - Quick Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check Python version
echo "✓ Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "  Found Python $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "✓ Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "  Virtual environment created"
else
    echo "  Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate
echo "  Virtual environment activated"
echo ""

# Upgrade pip
echo "✓ Upgrading pip..."
pip install --upgrade pip --quiet
echo "  pip upgraded"
echo ""

# Install dependencies
echo "✓ Installing dependencies..."
pip install -r requirements.txt --quiet
echo "  Dependencies installed:"
pip list | grep -E "python-binance|python-dotenv|requests" || true
echo ""

# Check .env file
echo "✓ Checking .env file..."
if [ ! -f ".env" ]; then
    echo "  Creating .env from .env.example..."
    cp .env.example .env
    echo "  ⚠️  Please edit .env and add your Binance testnet credentials:"
    echo "     - BINANCE_API_KEY"
    echo "     - BINANCE_API_SECRET"
    echo "     Get credentials from: https://testnet.binancefuture.com"
else
    echo "  .env file exists"
fi
echo ""

# Test installation
echo "✓ Testing installation..."
python -m bot --help > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "  ✅ Installation successful!"
else
    echo "  ⚠️  Installation test failed (missing .env credentials?)"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 Next Steps:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Edit .env with your Binance testnet credentials:"
echo "   nano .env"
echo ""
echo "2. Run your first order:"
echo "   python -m bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.1"
echo ""
echo "3. Check the logs:"
echo "   tail -f logs/logs.log"
echo ""
echo "4. For more help:"
echo "   python -m bot --help"
echo "   cat README.md"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Setup completed!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
