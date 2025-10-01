"""
Quick SmartStockAI Status Check
"""
import requests
import json
import sys
import os
from datetime import datetime

def check_system_status():
    """Quick system status check"""
    
    print("🎯 SmartStockAI Quick Status Check")
    print("=" * 50)
    print(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    status = {
        'api_running': False,
        'models_loaded': False,
        'data_available': False,
        'docker_ready': False
    }
    
    # 1. Check API Health
    print("🌐 Checking API Status...")
    try:
        response = requests.get("http://localhost:8002/health", timeout=5)
        if response.status_code == 200:
            print("  ✅ API is running and healthy")
            status['api_running'] = True
            
            # Check model status
            model_response = requests.get("http://localhost:8002/api/v1/model/status", timeout=10)
            if model_response.status_code == 200:
                models = model_response.json().get('models', {})
                gb_ready = models.get('gradient_boosting', {}).get('trained', False)
                lstm_ready = models.get('lstm', {}).get('trained', False)
                anomaly_ready = models.get('anomaly_detector', {}).get('trained', False)
                
                if gb_ready or lstm_ready or anomaly_ready:
                    print("  ✅ Models are loaded and ready")
                    status['models_loaded'] = True
                    
                    print(f"    • Gradient Boosting: {'✅' if gb_ready else '❌'}")
                    print(f"    • LSTM: {'✅' if lstm_ready else '❌'}")
                    print(f"    • Anomaly Detection: {'✅' if anomaly_ready else '❌'}")
                else:
                    print("  ⚠️ No models are trained yet")
            else:
                print("  ⚠️ Could not check model status")
        else:
            print(f"  ❌ API returned status code: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("  ❌ API is not running (Connection refused)")
        print("  💡 Start with: python smartstock_ai/api/main.py")
    except Exception as e:
        print(f"  ❌ API check failed: {e}")
    
    # 2. Check Data Availability
    print("\n📊 Checking Data Availability...")
    if os.path.exists("dataset/archive (1)/Historical Product Demand.csv"):
        print("  ✅ Dataset is available")
        status['data_available'] = True
        
        # Quick data stats
        try:
            sys.path.append('.')
            from smartstock_ai.data.loader import DataLoader
            loader = DataLoader()
            data = loader.load_data()
            print(f"    • Records: {len(data):,}")
            print(f"    • SKUs: {data['Product_Code'].nunique():,}")
            print(f"    • Warehouses: {data['Warehouse'].nunique()}")
        except Exception as e:
            print(f"  ⚠️ Could not load data: {e}")
    else:
        print("  ❌ Dataset not found")
        print("  💡 Expected: dataset/archive (1)/Historical Product Demand.csv")
    
    # 3. Check Docker Readiness
    print("\n🐳 Checking Docker Readiness...")
    docker_files = ['Dockerfile', 'docker-compose.yml', 'requirements.txt']
    docker_ready = all(os.path.exists(f) for f in docker_files)
    
    if docker_ready:
        print("  ✅ Docker files are ready")
        status['docker_ready'] = True
        print("  💡 Deploy with: docker-compose up --build")
    else:
        print("  ❌ Missing Docker files")
        for f in docker_files:
            exists = "✅" if os.path.exists(f) else "❌"
            print(f"    {exists} {f}")
    
    # 4. Check Models Directory
    print("\n🤖 Checking Saved Models...")
    models_dir = "models"
    if os.path.exists(models_dir):
        model_files = [f for f in os.listdir(models_dir) if f.endswith(('.joblib', '.pkl', '.h5'))]
        if model_files:
            print(f"  ✅ Found {len(model_files)} saved models")
            for model_file in model_files:
                print(f"    • {model_file}")
        else:
            print("  ⚠️ No saved models found")
            print("  💡 Train models with: python test_complete_system.py")
    else:
        print("  ❌ Models directory not found")
    
    # Overall Status
    print("\n" + "=" * 50)
    
    ready_count = sum(status.values())
    total_checks = len(status)
    
    if ready_count == total_checks:
        print("🎉 System Status: FULLY OPERATIONAL")
        print("✅ All systems are ready for production!")
    elif ready_count >= total_checks * 0.75:
        print("⚡ System Status: MOSTLY READY")
        print("⚠️ Some components need attention")
    else:
        print("🔧 System Status: NEEDS SETUP")
        print("❌ Several components need configuration")
    
    print(f"\n📊 Ready: {ready_count}/{total_checks} components")
    
    # Quick Start Instructions
    print("\n🚀 Quick Start Commands:")
    
    if not status['api_running']:
        print("1️⃣ Start API: python smartstock_ai/api/main.py")
    
    if not status['models_loaded']:
        print("2️⃣ Train Models: python test_complete_system.py")
    
    if status['api_running']:
        print("3️⃣ Open Dashboard: python run_dashboard.py")
        print("4️⃣ View API: http://localhost:8002")
    
    if status['docker_ready']:
        print("5️⃣ Docker Deploy: docker-compose up --build")
    
    return status

if __name__ == "__main__":
    check_system_status()