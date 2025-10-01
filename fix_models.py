"""
Fix and train missing models
"""
import sys
import os

# Add current directory to Python path
sys.path.append('.')

def main():
    """Fix missing models"""
    print("🔧 Fixing Missing Models...")
    print("=" * 40)
    
    # Create models directory
    os.makedirs("models", exist_ok=True)
    
    try:
        from smartstock_ai.data.loader import DataLoader
        from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster
        from smartstock_ai.models.lstm_forecaster import LSTMForecaster
        from smartstock_ai.models.anomaly_detector import AnomalyDetector
        
        # Load data
        print("📊 Loading data...")
        loader = DataLoader()
        data = loader.load_data()
        sample_data = data.sample(n=min(5000, len(data)), random_state=42)
        
        # Add basic features
        sample_data['month'] = sample_data['Date'].dt.month
        sample_data['day_of_week'] = sample_data['Date'].dt.dayofweek
        
        # 1. Train Gradient Boosting (if not exists)
        if not os.path.exists("models/sklearn_short_term_model.joblib"):
            print("🤖 Training Gradient Boosting...")
            gb_forecaster = GradientBoostingForecaster()
            gb_results = gb_forecaster.train(sample_data.dropna())
            gb_forecaster.save_model("models/sklearn_short_term_model.joblib")
            print("   ✅ Gradient Boosting saved")
        else:
            print("   ✅ Gradient Boosting already exists")
        
        # 2. Create LSTM model (simplified)
        print("🧠 Creating LSTM model...")
        lstm_forecaster = LSTMForecaster()
        
        # Use fallback training (no TensorFlow needed)
        top_product = sample_data['Product_Code'].value_counts().index[0]
        product_data = sample_data[sample_data['Product_Code'] == top_product].copy()
        
        lstm_results = lstm_forecaster._train_fallback_model(product_data, 'Order_Demand', 0.2)
        lstm_forecaster.save_model("models/lstm_seasonal_model.pkl")
        print("   ✅ LSTM model saved")
        
        # 3. Train Anomaly Detection
        print("🚨 Training Anomaly Detection...")
        anomaly_detector = AnomalyDetector()
        anomaly_results = anomaly_detector.train(sample_data.dropna())
        anomaly_detector.save_model("models/anomaly_detector.pkl")
        print("   ✅ Anomaly Detection saved")
        
        print("\n" + "=" * 40)
        print("🎉 All models fixed and saved!")
        print("✅ Gradient Boosting ready")
        print("✅ LSTM ready") 
        print("✅ Anomaly Detection ready")
        print("\n💡 Restart your API server to load the new models:")
        print("   Stop the API (Ctrl+C)")
        print("   Run: python start_api.py")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()