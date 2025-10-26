#!/bin/bash

# Biometric Attendance System - Quick Start Script
# This script sets up and runs the application

echo "╔═══════════════════════════════════════════════════════╗"
echo "║                                                       ║"
echo "║      🔐 BIOMETRIC ATTENDANCE SYSTEM SETUP 🔐         ║"
echo "║                                                       ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

echo ""
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✅ Dependencies installed"

echo ""
echo "╔═══════════════════════════════════════════════════════╗"
echo "║              🚀 STARTING APPLICATION 🚀               ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""
echo "📋 Demo Login Credentials:"
echo ""
echo "👨‍🎓 STUDENT:"
echo "   Email: john@student.com"
echo "   Password: password123"
echo ""
echo "👨‍🏫 TEACHER:"
echo "   Email: teacher@school.com"
echo "   Password: password123"
echo ""
echo "🌐 Opening browser at http://127.0.0.1:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "═══════════════════════════════════════════════════════"
echo ""

# Open browser (macOS)
sleep 2 && open http://127.0.0.1:5000 &

# Run the application
python app.py
