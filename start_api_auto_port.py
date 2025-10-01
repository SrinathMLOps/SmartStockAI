"""
Auto-port API startup script - finds available port automatically
"""
import sys
import os
import socket

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def find_free_port(start_port=9000):
    """Find a free port starting from start_port"""
    for port in range(start_port, start_port + 100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('localhost', port))
                return port
            except:
                continue
    return None

def main():
    print("🚀 Starting SmartStockAI API Server (Auto Port)...")
    
    # Find free port
    port = find_free_port()
    if not port:
        print("❌ No free ports found!")
        return
    
    try:
        from smartstock_ai.api.main import app
        import uvicorn
        
        print(f"📊 API will be available at: http://localhost:{port}")
        print(f"🔍 Health check: http://localhost:{port}/health")
        print(f"📖 API docs: http://localhost:{port}/docs")
        print(f"\n💡 Update your dashboard to use port {port}")
        print("\nPress Ctrl+C to stop the server")
        print("=" * 50)
        
        # Start the server
        uvicorn.run(app, host="0.0.0.0", port=port, reload=False)
        
    except Exception as e:
        print(f"❌ Error starting API: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()