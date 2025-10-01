"""
Launch SmartStockAI Dashboard
"""
import subprocess
import sys
import os
import time
import threading
import requests

def start_api_server():
    """Start the FastAPI server in background"""
    print("🚀 Starting SmartStockAI API server...")
    try:
        subprocess.Popen([
            sys.executable, "smartstock_ai/api/main.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for API to start
        for i in range(30):  # Wait up to 30 seconds
            try:
                response = requests.get("http://localhost:8002/health", timeout=2)
                if response.status_code == 200:
                    print("✅ API server is running!")
                    return True
            except:
                time.sleep(1)
        
        print("⚠️ API server may not be ready yet")
        return False
        
    except Exception as e:
        print(f"❌ Failed to start API server: {e}")
        return False

def start_dashboard():
    """Start the Streamlit dashboard"""
    print("📊 Starting SmartStockAI Dashboard...")
    
    try:
        # Install streamlit if not available
        try:
            import streamlit
        except ImportError:
            print("📦 Installing Streamlit...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit", "plotly"])
        
        # Start dashboard
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "smartstock_ai/dashboard/web_dashboard.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
        
    except Exception as e:
        print(f"❌ Failed to start dashboard: {e}")

def main():
    """Main launcher"""
    print("🎯 SmartStockAI System Launcher")
    print("=" * 50)
    
    # Check if API is already running
    try:
        response = requests.get("http://localhost:8002/health", timeout=2)
        if response.status_code == 200:
            print("✅ API server already running")
        else:
            start_api_server()
    except:
        start_api_server()
    
    # Start dashboard
    print("\n📊 Launching Dashboard...")
    print("Dashboard will open at: http://localhost:8501")
    print("\nPress Ctrl+C to stop")
    
    start_dashboard()

if __name__ == "__main__":
    main()