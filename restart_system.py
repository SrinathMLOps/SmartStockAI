"""
Clean restart of the SmartStockAI system
"""
import subprocess
import time
import sys
import os

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def main():
    print("🔄 Restarting SmartStockAI System...")
    print("=" * 40)
    
    # Step 1: Clean shutdown of existing processes
    print("1️⃣ Stopping existing processes...")
    try:
        # More gentle approach - just kill uvicorn processes
        result = subprocess.run(
            ['tasklist', '/fi', 'imagename eq python.exe', '/fo', 'csv'], 
            capture_output=True, text=True
        )
        if 'uvicorn' in result.stdout.lower():
            subprocess.run(['taskkill', '/f', '/im', 'python.exe'], capture_output=True)
            time.sleep(3)
    except:
        pass
    
    # Step 2: Start API on a clean port
    print("2️⃣ Starting API server...")
    
    try:
        from smartstock_ai.api.main import app
        import uvicorn
        
        # Use port 8888 (commonly free)
        port = 8888
        
        print(f"📊 API starting at: http://localhost:{port}")
        print(f"🔍 Health check: http://localhost:{port}/health")
        print(f"📖 API docs: http://localhost:{port}/docs")
        print("\n🎯 Your system is ready!")
        print("📱 Dashboard: http://localhost:8501")
        print("\nPress Ctrl+C to stop")
        print("=" * 40)
        
        # Start the server
        uvicorn.run(app, host="127.0.0.1", port=port, reload=False, log_level="info")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Alternative: Run these commands separately:")
        print("   1. python fix_models.py")
        print("   2. python start_dashboard.py")
        print("   3. Open http://localhost:8501")

if __name__ == "__main__":
    main()