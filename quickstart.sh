#!/bin/bash
# Quick Start Script for Emotion Detection System
# Linux / macOS

echo "======================================"
echo "Emotion Detection System - Quick Start"
echo "======================================"
echo ""

# Navigate to project
cd "$(dirname "$0")" || exit
echo "✓ Navigated to project directory"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo "Installing dependencies... (this may take 2-3 minutes)"
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create necessary directories
mkdir -p data logs assets/models
echo "✓ Directory structure created"

# Create .env if doesn't exist
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ .env file created"
else
    echo "✓ .env file already exists"
fi

# Display instructions
echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "To start the application, run:"
echo "  streamlit run app.py"
echo ""
echo "The app will open at: http://localhost:8501"
echo ""
echo "Press Enter to start the application..."
read -r

# Run the Streamlit app
streamlit run app.py
