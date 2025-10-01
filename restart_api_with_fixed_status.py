"""
Restart API with fixed model status
"""
import subprocess
import sys
import time
import requests

def kill_existing_api():
    """Kill any existing API processes"""
    print("🔄 Stopping existing API...")
    try:
        # Kill processes on port 8003
        result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
        lines = result.stdout.split('\n')
        
        for line in lines:
            if ':8003' in line and 'LISTENING' in line:
                parts = line.split()
                if len(parts) > 4:
                    pid = parts[-1]
                    print(f"   Killing process {pid} on port 8003")
                    subprocess.run(['taskkill', '/F', '/PID', pid], capture_output=True)
        
        time.sleep(2)
        print("✅ Existing processes stopped")
    except:
        print("⚠️ Could not stop existing processes")

def start_fixed_api():
    """Start API with fixed model status"""
    print("🚀 Starting API with fixed model status...")
    
    try:
        # Start the API in background
        process = subprocess.Popen([sys.executable, "working_api.py"])
        
        # Wait for API to start
        print("⏳ Waiting for API to start...")
        for i in range(10):
            try:
                response = requests.get("http://localhost:8003/health", timeout=2)
                if response.status_code == 200:
                    print("✅ API started successfully!")
                    return True
            except:
                time.sleep(1)
        
        print("❌ API failed to start")
        return False
        
    except Exception as e:
        print(f"❌ Error starting API: {e}")
        return False

def test_fixed_status():
    """Test the fixed model status"""
    print("🧪 Testing fixed model status...")
    
    try:
        response = requests.get("http://localhost:8003/api/v1/model/status", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            models = data.get('models', {})
            
            # Check each model
            gb_trained = models.get('gradient_boosting', {}).get('trained', False)
            lstm_trained = models.get('lstm', {}).get('trained', False)
            anomaly_trained = models.get('anomaly_detector', {}).get('trained', False)
            
            print("📊 Model Status Check:")
            print(f"   🤖 Gradient Boosting: {'✅ Trained' if gb_trained else '❌ Not Trained'}")
            print(f"   🧠 LSTM: {'✅ Trained' if lstm_trained else '❌ Not Trained'}")
            print(f"   🚨 Anomaly Detector: {'✅ Trained' if anomaly_trained else '❌ Not Trained'}")
            
            if gb_trained and lstm_trained and anomaly_trained:
                print("\n🎉 All models showing as trained!")
                return True
            else:
                print("\n⚠️ Some models not showing as trained")
                return False
        else:
            print(f"❌ API returned status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing status: {e}")
        return False

def main():
    print("🔧 Restart API with Fixed Model Status")
    print("=" * 50)
    
    # Step 1: Kill existing API
    kill_existing_api()
    
    # Step 2: Start fixed API
    if start_fixed_api():
        # Step 3: Test the fix
        if test_fixed_status():
            print("\n" + "=" * 50)
            print("🎉 SUCCESS! API is now returning correct model status")
            print("📊 Your dashboard should now show all models as trained")
            print("🔄 Refresh your dashboard to see the changes")
            print("🌐 Dashboard: http://localhost:8501 or http://localhost:8502")
        else:
            print("\n❌ Model status still not correct")
    else:
        print("\n❌ Failed to start API")

if __name__ == "__main__":
    main()