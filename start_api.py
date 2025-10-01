"""
Simple API launcher that fixes Python path issues
"""
import sys
import os

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Now import and run the API
try:
    from smartstock_ai.api.main import app
    import uvicorn
    
    print("🚀 Starting SmartStockAI API Server...")
    print("📊 API will be available at: http://localhost:8002")
    print("🔍 Health check: http://localhost:8002/health")
    print("📖 API docs: http://localhost:8002/docs")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start the server
    uvicorn.run(app, host="0.0.0.0", port=8002)
    
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("💡 Installing missing packages...")
    
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "fastapi", "uvicorn"])
    
    print("✅ Packages installed. Please run this script again.")
    
except Exception as e:
    print(f"❌ Error starting API: {e}")
    print("💡 Try running: python test_complete_system.py first")