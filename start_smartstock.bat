@echo off
echo 🎯 SmartStockAI Quick Launcher
echo ================================

echo 📦 Installing dependencies...
pip install -r requirements.txt

echo.
echo 🔍 Checking system status...
python quick_status_check.py

echo.
echo 🤖 Training models and testing system...
python test_complete_system.py

echo.
echo 🚀 Starting API server...
echo ⚠️  Keep this window open! API server will run here.
echo 📊 Dashboard will open in your browser automatically.
echo.
echo Press Ctrl+C to stop the server when done.
echo.

start /B python run_dashboard.py
python smartstock_ai/api/main.py

pause