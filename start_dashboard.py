"""
Simple dashboard launcher that fixes Python path issues
"""
import sys
import os
import subprocess
import time
import requests

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def check_api_running():
    """Check if API is running"""
    try:
        response = requests.get("http://localhost:8002/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def start_api_if_needed():
    """Start API if not running"""
    if not check_api_running():
        print("🚀 Starting API server in background...")
        try:
            # Start API in background
            subprocess.Popen([sys.executable, "start_api.py"], 
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait for API to start
            for i in range(15):
                if check_api_running():
                    print("✅ API server is running!")
                    break
                time.sleep(1)
            else:
                print("⚠️ API server may still be starting...")
        except Exception as e:
            print(f"❌ Could not start API: {e}")

def main():
    """Main launcher"""
    print("🎯 SmartStockAI Dashboard Launcher")
    print("=" * 40)
    
    # Check and start API if needed
    start_api_if_needed()
    
    # Install streamlit if needed
    try:
        import streamlit
    except ImportError:
        print("📦 Installing Streamlit...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit", "plotly"])
    
    # Start dashboard
    print("📊 Starting SmartStockAI Dashboard...")
    print("🌐 Dashboard will open at: http://localhost:8501")
    print("🔍 API available at: http://localhost:8002")
    print("\nPress Ctrl+C to stop")
    print("=" * 40)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "smartstock_ai/dashboard/web_dashboard.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")
        print("💡 Try installing streamlit: pip install streamlit plotly")

if __name__ == "__main__":
    main()