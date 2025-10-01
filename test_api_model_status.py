"""
Test API model status response
"""
import requests
import json

def test_api_model_status():
    """Test the API model status endpoint"""
    print("🧪 Testing API Model Status...")
    print("=" * 40)
    
    try:
        # Test the model status endpoint
        response = requests.get("http://localhost:8003/api/v1/model/status", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API responded successfully")
            print("📊 Model Status Response:")
            print(json.dumps(data, indent=2))
            
            # Check if all expected models are present
            models = data.get('models', {})
            expected_models = ['gradient_boosting', 'lstm', 'anomaly_detector']
            
            print("\n🔍 Model Check:")
            for model in expected_models:
                if model in models:
                    model_info = models[model]
                    trained = model_info.get('trained', False)
                    accuracy = model_info.get('accuracy', 0)
                    status = model_info.get('status', 'unknown')
                    
                    print(f"   ✅ {model}: trained={trained}, accuracy={accuracy}, status={status}")
                else:
                    print(f"   ❌ {model}: MISSING")
            
            return True
        else:
            print(f"❌ API returned status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        return False

def test_dashboard_model_detection():
    """Test what the dashboard would see"""
    print("\n🔧 Testing Dashboard Model Detection...")
    
    try:
        response = requests.get("http://localhost:8003/api/v1/model/status", timeout=5)
        
        if response.status_code == 200:
            model_status = response.json()
            
            # Simulate dashboard checks
            gb_trained = model_status.get('models', {}).get('gradient_boosting', {}).get('trained')
            lstm_trained = model_status.get('models', {}).get('lstm', {}).get('trained')
            anomaly_trained = model_status.get('models', {}).get('anomaly_detector', {}).get('trained')
            
            print("📊 Dashboard would see:")
            print(f"   🤖 GB Model: {'Ready' if gb_trained else 'Not Ready'}")
            print(f"   🧠 LSTM Model: {'Ready' if lstm_trained else 'Not Ready'}")
            print(f"   🚨 Anomaly Det.: {'Active' if anomaly_trained else 'Inactive'}")
            
            if gb_trained and lstm_trained and anomaly_trained:
                print("\n🎉 All models should show as trained in dashboard!")
                return True
            else:
                print("\n⚠️ Some models may not show as trained")
                return False
        else:
            print("❌ Could not get model status")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("🧪 API Model Status Test")
    print("=" * 40)
    
    api_ok = test_api_model_status()
    dashboard_ok = test_dashboard_model_detection()
    
    print("\n" + "=" * 40)
    if api_ok and dashboard_ok:
        print("🎉 API is correctly configured!")
        print("💡 Your dashboard should now show all models as trained")
        print("🔄 Refresh your dashboard to see the changes")
    else:
        print("⚠️ There may be issues with model status display")

if __name__ == "__main__":
    main()