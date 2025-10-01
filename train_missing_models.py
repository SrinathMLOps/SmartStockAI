"""
Train missing LSTM and Anomaly Detection models
"""
import sys
import os

# Add current directory to Python path
sys.path.append('.')

def train_lstm_model():
    """Train LSTM model"""
    print("🧠 Training LSTM Model...")
    try:
        from smartstock_ai.data.loader import DataLoader
        from smartstock_ai.models.lstm_forecaster import LSTMForecaster
        
        # Load data
        loader = DataLoader()
        data = loader.load_data()
        
        # Focus on one product for LSTM
        top_product = data['Product_Code'].value_counts().index[0]
        product_data = data[data['Product_Code'] == top_product].copy()
        
        # Add time features
        product_data['month'] = product_data['Date'].dt.month
        product_data['day_of_week'] = product_data['Date'].dt.dayofweek
        product_data['is_weekend'] = (product_data['day_of_week'] >= 5).astype(int)
        product_data['quarter'] = product_data['Date'].dt.quarter
        
        # Train LSTM
        lstm_forecaster = LSTMForecaster()
        results = lstm_forecaster.train(product_data)
        
        # Save model
        lstm_forecaster.save_model("models/lstm_seasonal_model.pkl")
        
        print(f"   ✅ LSTM trained successfully!")
        print(f"   📊 Model ID: {results['model_id']}")
        return True
        
    except Exception as e:
        print(f"   ❌ LSTM training failed: {e}")
        return False

def train_anomaly_model():
    """Train Anomaly Detection model"""
    print("🚨 Training Anomaly Detection Model...")
    try:
        from smartstock_ai.data.loader import DataLoader
        from smartstock_ai.models.anomaly_detector import AnomalyDetector
        
        # Load data
        loader = DataLoader()
        data = loader.load_data()
        
        # Take sample for training
        sample_data = data.sample(n=min(10000, len(data)), random_state=42)
        
        # Train anomaly detector
        anomaly_detector = AnomalyDetector()
        results = anomaly_detector.train(sample_data.dropna())
        
        # Save model
        anomaly_detector.save_model("models/anomaly_detector_final.pkl")
        
        print(f"   ✅ Anomaly Detection trained successfully!")
        print(f"   📊 Anomaly rate: {results['anomaly_rate']:.2%}")
        return True
        
    except Exception as e:
        print(f"   ❌ Anomaly Detection training failed: {e}")
        return False

def main():
    """Main training function"""
    print("🎯 Training Missing Models")
    print("=" * 40)
    
    # Create models directory if it doesn't exist
    os.makedirs("models", exist_ok=True)
    
    # Train models
    lstm_success = train_lstm_model()
    anomaly_success = train_anomaly_model()
    
    print("\n" + "=" * 40)
    if lstm_success and anomaly_success:
        print("🎉 All models trained successfully!")
        print("✅ LSTM model ready")
        print("✅ Anomaly Detection ready")
        print("\n💡 Now run: python quick_status_check.py")
    else:
        print("⚠️ Some models failed to train")
        if not lstm_success:
            print("❌ LSTM model failed")
        if not anomaly_success:
            print("❌ Anomaly Detection failed")

if __name__ == "__main__":
    main()