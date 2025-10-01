#!/bin/bash

echo "🎯 SmartStockAI Quick Launcher"
echo "================================"

echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "🔍 Checking system status..."
python quick_status_check.py

echo ""
echo "🤖 Training models and testing system..."
python test_complete_system.py

echo ""
echo "🚀 Starting services..."
echo "⚠️  Keep this terminal open! API server will run here."
echo "📊 Dashboard will open in your browser automatically."
echo ""
echo "Press Ctrl+C to stop the server when done."
echo ""

# Start dashboard in background
python run_dashboard.py &

# Start API server in foreground
python smartstock_ai/api/main.py