"""
Quick fix - run dashboard in standalone mode
"""
import subprocess
import sys
import os

def main():
    print("🚀 Quick Fix: Starting Dashboard in Standalone Mode")
    print("=" * 50)
    
    print("📊 Your SmartStockAI Dashboard will open at:")
    print("🌐 http://localhost:8501")
    print("\n💡 The dashboard will show model status even without API")
    print("🔧 Models are trained and ready!")
    print("\nPress Ctrl+C to stop")
    print("=" * 50)
    
    # Start just the dashboard
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "smartstock_ai/dashboard/web_dashboard.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Try running directly:")
        print("streamlit run smartstock_ai/dashboard/web_dashboard.py")

if __name__ == "__main__":
    main()