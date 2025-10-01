"""
Show exactly what should be displaying in the dashboard
"""
import requests
import sys
import os
import pickle

# Add current directory to Python path
sys.path.insert(0, '.')

def show_expected_display():
    """Show what the dashboard should be displaying"""
    print("📊 WHAT YOUR DASHBOARD SHOULD SHOW")
    print("=" * 50)
    
    # 1. Model Status Section
    print("🤖 MODEL STATUS SECTION:")
    try:
        response = requests.get("http://localhost:8003/api/v1/model/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = data.get('models', {})
            
            gb_trained = models.get('gradient_boosting', {}).get('trained', False)
            lstm_trained = models.get('lstm', {}).get('trained', False)
            anomaly_trained = models.get('anomaly_detector', {}).get('trained', False)
            
            print(f"   🤖 GB Model: {'✅ Ready (GREEN)' if gb_trained else '❌ Not Ready (YELLOW)'}")
            print(f"   🧠 LSTM Model: {'✅ Ready (GREEN)' if lstm_trained else '❌ Not Ready (YELLOW)'}")
            print(f"   🚨 Anomaly Det.: {'✅ Active (GREEN)' if anomaly_trained else '❌ Inactive (YELLOW)'}")
        else:
            print("   ❌ API Status: Offline (RED)")
    except:
        print("   ❌ API Status: Offline (RED)")
    
    # 2. FinOps Section
    print("\n💰 FINOPS SECTION:")
    try:
        with open("finops_data.pkl", "rb") as f:
            finops = pickle.load(f)
        
        dashboard_data = finops.get_dashboard_data()
        
        print(f"   📊 Total Spending: £{dashboard_data['summary']['total_spending_gbp']:.2f}")
        print(f"   📈 Active Models: {dashboard_data['summary']['active_models']}")
        print(f"   🎯 Average ROI: {dashboard_data['roi']['average_roi']:.1f}%")
        print(f"   💰 Total Investment: £{dashboard_data['roi']['total_investment']:.2f}")
        print(f"   💵 Total Savings: £{dashboard_data['roi']['total_savings']:.2f}")
        
        print("\n   📋 Model Costs:")
        for model, costs in dashboard_data['costs']['model_breakdown'].items():
            if isinstance(costs, dict):
                total = costs.get('total', 0)
                print(f"      {model}: £{total:.2f}")
                
    except Exception as e:
        print(f"   ❌ FinOps data not loaded: {e}")
    
    # 3. API Testing Section
    print("\n🔌 API TESTING SECTION:")
    try:
        # Test prediction
        test_data = {
            "product_code": "Product_0001",
            "warehouse": "Whse_J",
            "days_ahead": 7
        }
        
        response = requests.post("http://localhost:8003/api/v1/predict", json=test_data, timeout=10)
        if response.status_code == 200:
            pred_data = response.json()
            predictions = pred_data.get('predictions', [])
            confidence = pred_data.get('confidence', 0)
            
            print(f"   ✅ Predictions working: {len(predictions)} values")
            print(f"   📈 Sample predictions: {predictions[:3] if predictions else 'None'}")
            print(f"   🎯 Confidence: {confidence:.1%}")
        else:
            print("   ❌ Predictions not working")
    except Exception as e:
        print(f"   ❌ API predictions failed: {e}")

def check_dashboard_files():
    """Check if all required files exist"""
    print("\n📁 FILE CHECK:")
    
    files_to_check = [
        "finops_data.pkl",
        "models/sklearn_short_term_model.joblib",
        "models/lstm_seasonal_model.pkl", 
        "models/anomaly_detector.pkl"
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} MISSING")

def main():
    print("🔍 DASHBOARD DISPLAY DIAGNOSIS")
    print("=" * 50)
    
    show_expected_display()
    check_dashboard_files()
    
    print("\n" + "=" * 50)
    print("💡 IF YOU'RE STILL SEEING ZEROS OR 'NO':")
    print("   1. Hard refresh browser: Ctrl+F5")
    print("   2. Clear browser cache completely")
    print("   3. Open incognito/private window")
    print("   4. Try different browser")
    print("   5. Restart dashboard on new port")
    
    print("\n🌐 DASHBOARD URLS TO TRY:")
    print("   http://localhost:8501")
    print("   http://localhost:8502") 
    print("   http://localhost:8504")
    print("   http://localhost:8505")

if __name__ == "__main__":
    main()