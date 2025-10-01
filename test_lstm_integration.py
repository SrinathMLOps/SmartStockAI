"""
Integration test for LSTM model with actual dataset
"""
import sys
sys.path.append('.')

from smartstock_ai.data.loader import DataLoader
from smartstock_ai.models.lstm_forecaster import LSTMForecaster
import pandas as pd
import numpy as np
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Test LSTM model with actual dataset"""
    print("Testing LSTM Seasonal Forecasting Model...")
    print("=" * 60)
    
    # Load dataset
    loader = DataLoader()
    data = loader.load_data()
    
    # Focus on one product for seasonal analysis
    top_product = data['Product_Code'].value_counts().index[0]
    product_data = data[data['Product_Code'] == top_product].copy()
    product_data = product_data.sort_values('Date')
    
    print(f"Analyzing seasonal patterns for {top_product}")
    print(f"Data points: {len(product_data)}")
    print(f"Date range: {product_data['Date'].min()} to {product_data['Date'].max()}")
    
    # Create time features
    product_data['month'] = pd.to_datetime(product_data['Date']).dt.month
    product_data['day_of_week'] = pd.to_datetime(product_data['Date']).dt.dayofweek
    product_data['is_weekend'] = (product_data['day_of_week'] >= 5).astype(int)
    product_data['quarter'] = pd.to_datetime(product_data['Date']).dt.quarter
    
    # Initialize LSTM forecaster
    forecaster = LSTMForecaster(sequence_length=30, forecast_horizon=14)
    
    # Evaluate seasonal patterns
    print("\n1. Seasonal Pattern Analysis...")
    seasonal_analysis = forecaster.evaluate_seasonal_patterns(product_data)
    
    print("Monthly Patterns:")
    for month, avg_demand in seasonal_analysis['monthly_patterns']['averages'].items():
        print(f"  Month {month}: {avg_demand:.2f}")
    
    print(f"\nSeasonality Strength:")
    print(f"  Monthly variation: {seasonal_analysis['seasonality_strength']['monthly']:.2%}")
    print(f"  Quarterly variation: {seasonal_analysis['seasonality_strength']['quarterly']:.2%}")
    print(f"  Highly seasonal: {seasonal_analysis['seasonality_strength']['is_highly_seasonal']}")
    
    # Train model (using fallback since TensorFlow might not be available)
    print("\n2. Training Seasonal Model...")
    
    # Use sufficient data for training
    if len(product_data) >= 100:
        results = forecaster.train(product_data, validation_split=0.2)
        
        print(f"Training Results:")
        print(f"  Model ID: {results['model_id']}")
        print(f"  Training Duration: {results['training_duration_minutes']:.2f} minutes")
        
        val_metrics = results['validation_metrics']
        print(f"\nValidation Metrics:")
        print(f"  MAE: {val_metrics['mae']:.2f}")
        print(f"  RMSE: {val_metrics['rmse']:.2f}")
        print(f"  MAPE: {val_metrics['mape']:.2%}")
        print(f"  R² Score: {val_metrics['r2_score']:.3f}")
        
        # Make seasonal forecasts
        print("\n3. Generating Seasonal Forecasts...")
        recent_data = product_data.tail(60)  # Use last 60 days
        forecasts = forecaster.predict(recent_data, forecast_days=30)
        
        print(f"Generated {len(forecasts)} seasonal forecasts:")
        for i, forecast in enumerate(forecasts[:7]):  # Show first week
            print(f"  Day {i+1}: {forecast.predicted_demand:.2f} units (confidence: {forecast.confidence_score:.2f})")
        
        # Save model
        try:
            model_path = f"models/lstm_seasonal_{top_product}.pkl"
            forecaster.save_model(model_path)
            print(f"\n💾 Model saved to {model_path}")
        except Exception as e:
            print(f"❌ Could not save model: {e}")
        
        print("\n✅ LSTM seasonal forecasting completed successfully!")
    else:
        print("❌ Insufficient data for LSTM training")

if __name__ == "__main__":
    main()