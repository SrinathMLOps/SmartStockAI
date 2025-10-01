"""
Diagnose what's wrong with the SmartStockAI system
"""
import sys
import os

# Add current directory to Python path
sys.path.insert(0, '.')

def check_models():
    """Check if models exist and can load"""
    print("🔍 Checking Models...")
    
    model_files = [
        "models/sklearn_short_term_model.joblib",
        "models/lstm_seasonal_model.pkl", 
        "models/anomaly_detector.pkl"
    ]
    
    for model_file in model_files:
        if os.path.exists(model_file):
            print(f"  ✅ {model_file} exists")
        else:
            print(f"  ❌ {model_file} missing")
    
    # Try loading models
    try:
        from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster
        gb = GradientBoostingForecaster()
        gb.load_model("models/sklearn_short_term_model.joblib")
        print("  ✅ Gradient Boosting loads successfully")
    except Exception as e:
        print(f"  ❌ Gradient Boosting error: {e}")
    
    try:
        from smartstock_ai.models.lstm_forecaster import LSTMForecaster
        lstm = LSTMForecaster()
        lstm.load_model("models/lstm_seasonal_model.pkl")
        print("  ✅ LSTM loads successfully")
    except Exception as e:
        print(f"  ❌ LSTM error: {e}")

def check_data():
    """Check if data loads"""
    print("\n📊 Checking Data...")
    
    try:
        from smartstock_ai.data.loader import DataLoader
        loader = DataLoader()
        data = loader.load_data()
        print(f"  ✅ Data loaded: {len(data)} records")
        print(f"  📅 Date range: {data['Date'].min()} to {data['Date'].max()}")
        print(f"  🏷️  Products: {data['Product_Code'].nunique()}")
        return data
    except Exception as e:
        print(f"  ❌ Data loading error: {e}")
        return None

def test_predictions():
    """Test if we can make predictions"""
    print("\n🎯 Testing Predictions...")
    
    try:
        data = check_data()
        if data is None:
            return
        
        # Get a sample product
        sample_product = data['Product_Code'].iloc[0]
        sample_warehouse = data['Warehouse'].iloc[0]
        
        print(f"  🧪 Testing with Product: {sample_product}")
        
        # Test Gradient Boosting
        from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster
        gb = GradientBoostingForecaster()
        gb.load_model("models/sklearn_short_term_model.joblib")
        
        # Make a simple prediction
        sample_data = data.head(100).copy()
        sample_data['month'] = sample_data['Date'].dt.month
        sample_data['day_of_week'] = sample_data['Date'].dt.dayofweek
        
        prediction = gb.predict(sample_data.dropna())
        print(f"  ✅ Gradient Boosting prediction: {prediction[:5]}")
        
    except Exception as e:
        print(f"  ❌ Prediction error: {e}")
        import traceback
        traceback.print_exc()

def main():
    print("🔧 SmartStockAI System Diagnosis")
    print("=" * 40)
    
    check_models()
    check_data()
    test_predictions()
    
    print("\n" + "=" * 40)
    print("💡 If everything looks good, the issue is likely:")
    print("   1. Dashboard can't connect to API")
    print("   2. Port conflicts preventing startup")
    print("   3. Dashboard showing cached/default values")

if __name__ == "__main__":
    main()