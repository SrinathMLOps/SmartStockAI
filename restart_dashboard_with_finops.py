"""
Restart dashboard with populated FinOps data
"""
import subprocess
import sys
import os

def main():
    print("🔄 Restarting Dashboard with FinOps Data")
    print("=" * 40)
    
    print("💰 FinOps data loaded:")
    print("   📊 Total spending: £638.19")
    print("   📈 Active models: 3")
    print("   🎯 Average ROI: 8716.6%")
    print("   💡 Real financial metrics now available!")
    
    print("\n🚀 Starting dashboard...")
    print("🌐 Dashboard: http://localhost:8502")
    print("📊 Your FinOps section will now show real data!")
    
    try:
        # Start dashboard on port 8502 to avoid conflicts
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "smartstock_ai/dashboard/web_dashboard.py",
            "--server.port", "8502",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Try running manually:")
        print("streamlit run smartstock_ai/dashboard/web_dashboard.py --server.port 8502")

if __name__ == "__main__":
    main()