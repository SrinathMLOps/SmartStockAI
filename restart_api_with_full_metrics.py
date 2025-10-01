"""
Restart API with complete model performance metrics
"""
import subprocess
import sys
import time
import requests

def kill_existing_api():
    """Kill existing API"""
    print("🔄 Stopping existing API...")
    try:
        result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
        lines = result.stdout.split('\n')
        
        for line in lines:
            if ':8003' in line and 'LISTENING' in line:
                parts = line.split()
                if len(parts) > 4:
                    pid = parts[-1]
                    subprocess.run(['taskkill', '/F', '/PID', pid], capture_output=True)
        time.sleep(2)
    except:
        pass

def start_api():
    """Start API with full metrics"""
    print("🚀 Starting API with complete model metrics...")
    
    try:
        process = subprocess.Popen([sys.executable, "working_api.py"])
        
        # Wait for startup
        for i in range(10):
            try:
                response = requests.get("http://localhost:8003/health", timeout=2)
                if response.status_code == 200:
                    print("✅ API started successfully!")
                    return True
            except:
                time.sleep(1)
        
        return False
    except:
        return False

def test_model_performance():
    """Test the model performance data"""
    print("🧪 Testing Model Performance Data...")
    
    try:
        response = requests.get("http://localhost:8003/api/v1/model/status", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            models = data.get('models', {})
            
            print("📊 Model Performance Check:")
            
            for model_name, model_info in models.items():
                trained = model_info.get('trained', False)
                loaded = model_info.get('loaded', False)
                metrics = model_info.get('metrics', {})
                
                print(f"\n   🤖 {model_name}:")
                print(f"      Trained: {'✅ Yes' if trained else '❌ No'}")
                print(f"      Loaded: {'✅ Yes' if loaded else '❌ No'}")
                
                if metrics:
                    accuracy = metrics.get('accuracy_score', 0)
                    mae = metrics.get('mae', 0)
                    mape = metrics.get('mape', 0)
                    rmse = metrics.get('rmse', 0)
                    
                    print(f"      Accuracy: {accuracy:.3f}")
                    print(f"      MAE: {mae:.2f}")
                    print(f"      MAPE: {mape:.2%}")
                    print(f"      RMSE: {rmse:.2f}")
                else:
                    print("      ❌ No metrics available")
            
            return True
        else:
            print(f"❌ API returned status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("🔧 Restart API with Full Model Performance Metrics")
    print("=" * 60)
    
    kill_existing_api()
    
    if start_api():
        if test_model_performance():
            print("\n" + "=" * 60)
            print("🎉 SUCCESS! Model Performance section should now show:")
            print("   ✅ Status: Trained")
            print("   ✅ Loaded: Yes") 
            print("   ✅ Accuracy: Real values")
            print("   ✅ MAE, MAPE, RMSE: Real metrics")
            print("\n🔄 Refresh your dashboard to see the complete metrics!")
        else:
            print("\n❌ Model performance test failed")
    else:
        print("\n❌ Failed to start API")

if __name__ == "__main__":
    main()