"""
Start fresh dashboard to avoid caching issues
"""
import subprocess
import sys

def main():
    print("🔄 Starting Fresh Dashboard (No Cache)")
    print("=" * 40)
    print("🎯 This will start on a new port to avoid browser caching")
    print("🌐 Dashboard will open at: http://localhost:8505")
    print("✅ All models should now show as trained!")
    print("\nPress Ctrl+C to stop")
    print("=" * 40)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "smartstock_ai/dashboard/web_dashboard.py",
            "--server.port", "8505",
            "--server.address", "localhost",
            "--server.headless", "true"
        ])
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Try opening manually:")
        print("   1. Open command prompt")
        print("   2. Run: python -m streamlit run smartstock_ai/dashboard/web_dashboard.py --server.port 8505")

if __name__ == "__main__":
    main()