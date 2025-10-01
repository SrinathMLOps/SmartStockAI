"""
Debug what the dashboard is actually seeing
"""
import requests
import sys
import os

# Add current directory to Python path
sys.path.insert(0, '.')

def test_dashboard_api_connection():
    """Test what the dashboard sees from the API"""
    print("🔍 Debugging Dashboard Connection")
    print("=" * 40)
    
    # Test the exact same calls the dashboard makes
    api_url = "http://localhost:8003"
    
    print(f"📡 Testing API at: {api_url}")
    
    # 1. Test health check
    try:
        health_response = requests.get(f"{api_url}/health", timeout=5)
        print(f"🏥 Health Check: {health_response.status_code}")
        if health_response.status_code == 200:
            print(f"   Response: {health_response.json()}")
        else:
            print(f"   Error: {health_response.text}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False
    
    # 2. Test model status (what dashboard actually calls)
    try:
        model_response = requests.get(f"{api_url}/api/v1/model/status", timeout=10)
        print(f"🤖 Model Status: {model_response.status_code}")
        
        if model_response.status_code == 200:
            model_data = model_response.json()
            print(f"   Full Response: {model_data}")
            
            # Test exact dashboard logic
            models = model_data.get('models', {})
            
            print("\n🔍 Dashboard Logic Test:")
            
            # Gradient Boosting check
            gb_data = models.get('gradient_boosting', {})
            gb_trained = gb_data.get('trained')
            print(f"   gradient_boosting data: {gb_data}")
            print(f"   gradient_boosting.trained: {gb_trained}")
            print(f"   Dashboard shows GB: {'Ready' if gb_trained else 'Not Ready'}")
            
            # LSTM check  
            lstm_data = models.get('lstm', {})
            lstm_trained = lstm_data.get('trained')
            print(f"   lstm data: {lstm_data}")
            print(f"   lstm.trained: {lstm_trained}")
            print(f"   Dashboard shows LSTM: {'Ready' if lstm_trained else 'Not Ready'}")
            
            # Anomaly Detector check
            anomaly_data = models.get('anomaly_detector', {})
            anomaly_trained = anomaly_data.get('trained')
            print(f"   anomaly_detector data: {anomaly_data}")
            print(f"   anomaly_detector.trained: {anomaly_trained}")
            print(f"   Dashboard shows Anomaly: {'Active' if anomaly_trained else 'Inactive'}")
            
            return True
        else:
            print(f"   Error: {model_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Model status failed: {e}")
        return False

def test_dashboard_class():
    """Test the dashboard class directly"""
    print("\n🔧 Testing Dashboard Class Directly")
    print("=" * 40)
    
    try:
        from smartstock_ai.dashboard.web_dashboard import SmartStockDashboard
        
        dashboard = SmartStockDashboard()
        print(f"📡 Dashboard API URL: {dashboard.api_base_url}")
        
        # Test API health check
        api_healthy, health_data = dashboard.check_api_health()
        print(f"🏥 API Healthy: {api_healthy}")
        if health_data:
            print(f"   Health Data: {health_data}")
        
        # Test model status
        model_status = dashboard.get_model_status()
        print(f"🤖 Model Status: {model_status}")
        
        if model_status:
            models = model_status.get('models', {})
            print("\n📊 What Dashboard Actually Sees:")
            
            for model_name in ['gradient_boosting', 'lstm', 'anomaly_detector']:
                model_info = models.get(model_name, {})
                trained = model_info.get('trained', False)
                print(f"   {model_name}: trained={trained}, data={model_info}")
        
        return True
        
    except Exception as e:
        print(f"❌ Dashboard class test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_dashboard_url():
    """Check what URL the dashboard is actually using"""
    print("\n🌐 Checking Dashboard Configuration")
    print("=" * 40)
    
    try:
        # Read the dashboard file to see the current API URL
        with open("smartstock_ai/dashboard/web_dashboard.py", "r", encoding='utf-8') as f:
            content = f.read()
        
        # Find the API URL line
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'api_base_url' in line and 'localhost' in line:
                print(f"📡 Dashboard API URL (line {i+1}): {line.strip()}")
        
        return True
        
    except Exception as e:
        print(f"❌ Could not read dashboard config: {e}")
        return False

def main():
    print("🚨 DASHBOARD DEBUG - Why Models Not Showing Trained")
    print("=" * 60)
    
    # Test 1: Direct API calls
    api_ok = test_dashboard_api_connection()
    
    # Test 2: Dashboard class
    dashboard_ok = test_dashboard_class()
    
    # Test 3: Dashboard config
    config_ok = check_dashboard_url()
    
    print("\n" + "=" * 60)
    print("🎯 DIAGNOSIS COMPLETE")
    
    if api_ok and dashboard_ok:
        print("✅ API and Dashboard are working correctly")
        print("💡 The issue might be browser caching")
        print("🔄 Try: Ctrl+F5 to hard refresh your dashboard")
    else:
        print("❌ Found issues that need fixing")
        if not api_ok:
            print("   - API connection problems")
        if not dashboard_ok:
            print("   - Dashboard class problems")

if __name__ == "__main__":
    main()