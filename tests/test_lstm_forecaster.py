"""
Unit tests for LSTM forecaster
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import tempfile
import os

from smartstock_ai.models.lstm_forecaster import LSTMForecaster
from smartstock_ai.data.models import ForecastType


class TestLSTMForecaster:
    """Test cases for LSTMForecaster class"""
    
    def create_seasonal_data(self, n_days: int = 365) -> pd.DataFrame:
        """Create sample data with seasonal patterns"""
        np.random.seed(42)
        
        start_date = datetime(2022, 1, 1)
        dates = [start_date + timedelta(days=i) for i in range(n_days)]
        
        data = []
        for i, date in enumerate(dates):
            # Create seasonal pattern
            day_of_year = date.timetuple().tm_yday
            
            # Base demand with trend
            base_demand = 1000 + i * 0.5
            
            # Seasonal components
            yearly_cycle = 200 * np.sin(2 * np.pi * day_of_year / 365)
            monthly_cycle = 100 * np.sin(2 * np.pi * date.month / 12)
            weekly_cycle = 50 * np.sin(2 * np.pi * date.weekday() / 7)
            
            # Random noise
            noise = np.random.normal(0, 50)
            
            demand = max(0, base_demand + yearly_cycle + monthly_cycle + weekly_cycle + noise)
            
            data.append({
                'Product_Code': 'SKU_001',
                'Warehouse': 'Whse_A',
                'Product_Category': 'Category_001',
                'Date': date,
                'Order_Demand': demand,
                'month': date.month,
                'day_of_week': date.weekday(),
                'is_weekend': int(date.weekday() >= 5),
                'quarter': (date.month - 1) // 3 + 1
            })
        
        return pd.DataFrame(data)
    
    def test_forecaster_initialization(self):
        """Test LSTM forecaster initialization"""
        forecaster = LSTMForecaster(sequence_length=30, forecast_horizon=7)
        
        assert forecaster.sequence_length == 30
        assert forecaster.forecast_horizon == 7
        assert not forecaster.is_trained
        assert forecaster.model is None
    
    def test_prepare_sequences(self):
        """Test sequence preparation for LSTM"""
        df = self.create_seasonal_data(200)
        forecaster = LSTMForecaster(sequence_length=30, forecast_horizon=7)
        
        X_seq, y_seq, feature_seq = forecaster.prepare_sequences(df)
        
        # Check sequence shapes
        expected_sequences = len(df) - forecaster.sequence_length - forecaster.forecast_horizon + 1
        assert len(X_seq) == expected_sequences
        assert len(y_seq) == expected_sequences
        assert X_seq.shape[1] == forecaster.sequence_length
        assert y_seq.shape[1] == forecaster.forecast_horizon
        
        # Check that sequences are properly scaled (between 0 and 1)
        assert X_seq.min() >= 0
        assert X_seq.max() <= 1
    
    def test_seasonal_pattern_evaluation(self):
        """Test seasonal pattern evaluation"""
        df = self.create_seasonal_data(365)
        forecaster = LSTMForecaster()
        
        seasonal_analysis = forecaster.evaluate_seasonal_patterns(df)
        
        # Check analysis structure
        assert 'monthly_patterns' in seasonal_analysis
        assert 'quarterly_patterns' in seasonal_analysis
        assert 'day_of_week_patterns' in seasonal_analysis
        assert 'yearly_trends' in seasonal_analysis
        assert 'seasonality_strength' in seasonal_analysis
        
        # Check that monthly patterns are detected
        monthly_avgs = seasonal_analysis['monthly_patterns']['averages']
        assert len(monthly_avgs) == 12
        
        # Check seasonality detection
        seasonality = seasonal_analysis['seasonality_strength']
        assert 'monthly' in seasonality
        assert 'quarterly' in seasonality
        assert 'is_highly_seasonal' in seasonality
    
    def test_fallback_training(self):
        """Test fallback training method (when TensorFlow not available)"""
        df = self.create_seasonal_data(300)
        forecaster = LSTMForecaster(sequence_length=30, forecast_horizon=7)
        
        # Force fallback training
        results = forecaster._train_fallback_model(df, 'Order_Demand', 0.2)
        
        # Check that model is trained
        assert forecaster.is_trained
        assert forecaster.model is not None
        assert forecaster.model_metrics is not None
        
        # Check results structure
        assert 'model_id' in results
        assert 'training_duration_minutes' in results
        assert 'train_metrics' in results
        assert 'validation_metrics' in results
        
        # Check that metrics are reasonable
        val_metrics = results['validation_metrics']
        assert val_metrics['mae'] > 0
        assert 0 <= val_metrics['mape'] <= 1
    
    def test_fallback_predictions(self):
        """Test fallback prediction method"""
        df = self.create_seasonal_data(300)
        forecaster = LSTMForecaster(sequence_length=30, forecast_horizon=7)
        
        # Train using fallback method
        forecaster._train_fallback_model(df, 'Order_Demand', 0.2)
        
        # Make predictions
        test_df = df.tail(50)  # Use last 50 days for prediction
        forecasts = forecaster._predict_fallback(test_df, forecast_days=14)
        
        # Check predictions
        assert len(forecasts) == 14
        
        for forecast in forecasts:
            assert forecast.sku_id == 'SKU_001'
            assert forecast.warehouse_id == 'Whse_A'
            assert forecast.predicted_demand >= 0
            assert 0 <= forecast.confidence_score <= 1
            assert forecast.forecast_type == ForecastType.SEASONAL
    
    def test_model_save_and_load_fallback(self):
        """Test model saving and loading for fallback model"""
        df = self.create_seasonal_data(200)
        forecaster = LSTMForecaster()
        
        # Train fallback model
        forecaster._train_fallback_model(df, 'Order_Demand', 0.2)
        
        # Save model
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp_file:
            filepath = tmp_file.name
        
        try:
            forecaster.save_model(filepath)
            
            # Create new forecaster and load model
            new_forecaster = LSTMForecaster()
            new_forecaster.load_model(filepath)
            
            # Check that model is loaded correctly
            assert new_forecaster.is_trained
            assert new_forecaster.model is not None
            assert new_forecaster.model_metrics is not None
            
            # Test that loaded model can make predictions
            test_df = df.tail(30)
            forecasts = new_forecaster.predict(test_df, forecast_days=7)
            assert len(forecasts) == 7
            
        finally:
            if os.path.exists(filepath):
                os.unlink(filepath)
    
    def test_insufficient_data_handling(self):
        """Test handling of insufficient data"""
        # Create very small dataset
        df = self.create_seasonal_data(10)
        forecaster = LSTMForecaster(sequence_length=30, forecast_horizon=7)
        
        # Should handle gracefully
        X_seq, y_seq, feature_seq = forecaster.prepare_sequences(df)
        
        # Should return empty sequences
        assert len(X_seq) == 0
        assert len(y_seq) == 0
    
    def test_prediction_without_training(self):
        """Test that predictions fail without training"""
        df = self.create_seasonal_data(100)
        forecaster = LSTMForecaster()
        
        with pytest.raises(ValueError, match="Model must be trained"):
            forecaster.predict(df)
    
    def test_save_without_training(self):
        """Test that saving fails without training"""
        forecaster = LSTMForecaster()
        
        with tempfile.NamedTemporaryFile(suffix='.pkl') as tmp_file:
            with pytest.raises(ValueError, match="Model must be trained"):
                forecaster.save_model(tmp_file.name)
    
    def test_metrics_calculation(self):
        """Test metrics calculation"""
        forecaster = LSTMForecaster()
        
        # Create test data
        y_true = np.array([100, 200, 150, 300, 250])
        y_pred = np.array([110, 190, 160, 280, 240])
        
        metrics = forecaster._calculate_metrics(y_true, y_pred)
        
        # Check that all metrics are calculated
        assert 'mae' in metrics
        assert 'mse' in metrics
        assert 'rmse' in metrics
        assert 'mape' in metrics
        assert 'r2_score' in metrics
        
        # Check that metrics are reasonable
        assert metrics['mae'] > 0
        assert metrics['rmse'] > 0
        assert 0 <= metrics['mape'] <= 1
        assert 0 <= metrics['r2_score'] <= 1
    
    def test_different_sequence_lengths(self):
        """Test with different sequence lengths"""
        df = self.create_seasonal_data(200)
        
        for seq_length in [7, 14, 30, 60]:
            forecaster = LSTMForecaster(sequence_length=seq_length, forecast_horizon=7)
            
            X_seq, y_seq, _ = forecaster.prepare_sequences(df)
            
            if len(X_seq) > 0:  # Only test if we have enough data
                assert X_seq.shape[1] == seq_length
                assert y_seq.shape[1] == 7  # forecast_horizon
    
    def test_feature_integration(self):
        """Test integration with additional features"""
        df = self.create_seasonal_data(200)
        forecaster = LSTMForecaster(sequence_length=30, forecast_horizon=7)
        
        feature_columns = ['month', 'day_of_week', 'is_weekend', 'quarter']
        X_seq, y_seq, feature_seq = forecaster.prepare_sequences(df, feature_columns=feature_columns)
        
        # Check that features are included
        if len(X_seq) > 0:
            assert feature_seq is not None
            assert feature_seq.shape[0] == len(X_seq)
            assert feature_seq.shape[1] == forecaster.sequence_length
            assert feature_seq.shape[2] == len(feature_columns)