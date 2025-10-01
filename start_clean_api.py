"""
Clean API startup script
"""
import sys
import os
import subprocess
import time

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def check_port_free(port):
    """Check if port is free"""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('localhost', port))
            return True
        except:
            return False

def main():
    print("🚀 Starting SmartStockAI API Server (Clean Start)...")
    
    # Check if port 8000 is free
    if not check_port_free(8000):
        print("⚠️  Port 8000 is busy. Trying to free it...")
        # Kill any existing uvicorn processes
        try:
            subprocess.run(["taskkill", "/f", "/im", "python.exe"], capture_output=True)
            time.sleep(2)
        except:
            pass
    
    try:
        from smartstock_ai.api.main import app
        import uvicorn
        
        print("📊 API will be available at: http://localhost:8000")
        print("🔍 Health check: http://localhost:8000/health")
        print("📖 API docs: http://localhost:8000/docs")
        print("\nPress Ctrl+C to stop the server")
        print("=" * 50)
        
        # Start the server
        uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
        
    except Exception as e:
        print(f"❌ Error starting API: {e}")
        print("💡 Make sure all models are trained: python fix_models.py")

if __name__ == "__main__":
    main()