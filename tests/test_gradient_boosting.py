"""
Unit tests for Gradient Boosting forecaster
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import tempfile
import os

from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster
from smartstock_ai.data.models import ForecastType


class TestGradientBoostingForecaster:
    """Test cases for GradientBoostingForecaster class"""
    
    def create_sample_data(self, n_samples: int = 100) -> pd.DataFrame:
        """Create sample data for testing"""
        np.random.seed(42)
        
        dates = pd.date_range('2023-01-01', periods=n_samples, freq='D')
        
        data = []
        products = ['SKU_001', 'SKU_002', 'SKU_003']
        warehouses = ['Whse_A', 'Whse_B']
        categories = ['Cat_001', 'Cat_002']
        
        for i, date in enumerate(dates):
            product = np.random.choice(products)
            warehouse = np.random.choice(warehouses)
            category = np.random.choice(categories)
            
            # Create some pattern in demand
            base_demand = 100
            seasonal_effect = 50 * np.sin(2 * np.pi * i / 30)  # Monthly pattern
            trend = i * 0.5
            noise = np.random.normal(0, 20)
            
            demand = max(0, base_demand + seasonal_effect + trend + noise)
            
            data.append({
                'Product_Code': product,
                'Warehouse': warehouse,
                'Product_Category': category,
                'Date': date,
                'Order_Demand': demand,
                # Add some engineered features
                'month': date.month,
                'day_of_week': date.weekday(),
                'is_weekend': int(date.weekday() >= 5),
                'demand_lag_1': demand - 10 + np.random.normal(0, 5),  # Simulated lag
                'demand_rolling_mean_7': demand + np.random.normal(0, 10)  # Simulated rolling mean
            })
        
        return pd.DataFrame(data)
    
    def test_forecaster_initialization(self):
        """Test forecaster initialization"""
        # Test XGBoost initialization
        forecaster_xgb = GradientBoostingForecaster(model_type='xgboost')
        assert forecaster_xgb.model_type == 'xgboost'
        assert not forecaster_xgb.is_trained
        assert forecaster_xgb.model is None
        
        # Test LightGBM initialization
        forecaster_lgb = GradientBoostingForecaster(model_type='lightgbm')
        assert forecaster_lgb.model_type == 'lightgbm'
        assert not forecaster_lgb.is_trained
    
    def test_invalid_model_type(self):
        """Test initialization with invalid model type"""
        with pytest.raises(ValueError):
            forecaster = GradientBoostingForecaster(model_type='invalid')
            df = self.create_sample_data()
            forecaster.train(df)
    
    def test_prepare_features(self):
        """Test feature preparation"""
        df = self.create_sample_data()
        forecaster = GradientBoostingForecaster()
        
        X, y = forecaster.prepare_features(df)
        
        # Check that features and target are prepared correctly
        assert len(X) == len(df)
        assert len(y) == len(df)
        assert 'Order_Demand' not in X.columns
        assert 'Product_Code' not in X.columns  # Should be encoded
        assert 'Product_Code_encoded' in X.columns
        
        # Check that categorical variables are encoded
        assert 'Warehouse_encoded' in X.columns
        assert 'Product_Category_encoded' in X.columns
    
    def test_model_training_xgboost(self):
        """Test XGBoost model training"""
        df = self.create_sample_data(200)  # Larger sample for training
        forecaster = GradientBoostingForecaster(model_type='xgboost')
        
        results = forecaster.train(df, validation_split=0.2)
        
        # Check that model is trained
        assert forecaster.is_trained
        assert forecaster.model is not None
        assert forecaster.model_metrics is not None
        
        # Check results structure
        assert 'model_id' in results
        assert 'training_duration_minutes' in results
        assert 'train_metrics' in results
        assert 'validation_metrics' in results
        assert 'feature_importance' in results
        
        # Check metrics
        assert 'mae' in results['validation_metrics']
        assert 'mape' in results['validation_metrics']
        assert 'rmse' in results['validation_metrics']
        
        # Check that validation metrics are reasonable
        assert results['validation_metrics']['mae'] > 0
        assert 0 <= results['validation_metrics']['mape'] <= 1
    
    def test_model_training_lightgbm(self):
        """Test LightGBM model training"""
        df = self.create_sample_data(200)
        forecaster = GradientBoostingForecaster(model_type='lightgbm')
        
        results = forecaster.train(df, validation_split=0.2)
        
        # Check that model is trained
        assert forecaster.is_trained
        assert forecaster.model is not None
        
        # Check that it's a LightGBM model
        assert hasattr(forecaster.model, 'feature_importances_')
    
    def test_predictions(self):
        """Test making predictions"""
        df = self.create_sample_data(200)
        forecaster = GradientBoostingForecaster(model_type='xgboost')
        
        # Train model
        forecaster.train(df, validation_split=0.2)
        
        # Make predictions on a subset
        test_df = df.head(10)
        forecasts = forecaster.predict(test_df)
        
        # Check predictions
        assert len(forecasts) == 10
        
        for forecast in forecasts:
            assert forecast.sku_id in test_df['Product_Code'].values
            assert forecast.warehouse_id in test_df['Warehouse'].values
            assert forecast.predicted_demand >= 0  # Should be non-negative
            assert 0 <= forecast.confidence_score <= 1
            assert forecast.forecast_type == ForecastType.SHORT_TERM
    
    def test_predictions_without_training(self):
        """Test that predictions fail without training"""
        df = self.create_sample_data()
        forecaster = GradientBoostingForecaster()
        
        with pytest.raises(ValueError, match="Model must be trained"):
            forecaster.predict(df)
    
    def test_feature_importance(self):
        """Test feature importance extraction"""
        df = self.create_sample_data(200)
        forecaster = GradientBoostingForecaster(model_type='xgboost')
        
        # Train model
        forecaster.train(df)
        
        # Get feature importance
        importance = forecaster.get_feature_importance()
        
        # Check that importance is returned
        assert isinstance(importance, dict)
        assert len(importance) > 0
        
        # Check that all values are non-negative
        for feature, score in importance.items():
            assert score >= 0
    
    def test_model_save_and_load(self):
        """Test model saving and loading"""
        df = self.create_sample_data(200)
        forecaster = GradientBoostingForecaster(model_type='xgboost')
        
        # Train model
        forecaster.train(df)
        
        # Save model
        with tempfile.NamedTemporaryFile(suffix='.joblib', delete=False) as tmp_file:
            filepath = tmp_file.name
        
        try:
            forecaster.save_model(filepath)
            
            # Create new forecaster and load model
            new_forecaster = GradientBoostingForecaster()
            new_forecaster.load_model(filepath)
            
            # Check that model is loaded correctly
            assert new_forecaster.is_trained
            assert new_forecaster.model_type == 'xgboost'
            assert len(new_forecaster.feature_columns) > 0
            
            # Test that loaded model can make predictions
            test_df = df.head(5)
            forecasts = new_forecaster.predict(test_df)
            assert len(forecasts) == 5
            
        finally:
            if os.path.exists(filepath):
                os.unlink(filepath)
    
    def test_save_without_training(self):
        """Test that saving fails without training"""
        forecaster = GradientBoostingForecaster()
        
        with tempfile.NamedTemporaryFile(suffix='.joblib') as tmp_file:
            with pytest.raises(ValueError, match="Model must be trained"):
                forecaster.save_model(tmp_file.name)
    
    def test_evaluate_on_test_set(self):
        """Test model evaluation on test set"""
        df = self.create_sample_data(300)
        
        # Split data
        train_df = df.iloc[:200]
        test_df = df.iloc[200:]
        
        forecaster = GradientBoostingForecaster(model_type='xgboost')
        
        # Train model
        forecaster.train(train_df)
        
        # Evaluate on test set
        results = forecaster.evaluate_on_test_set(test_df)
        
        # Check results structure
        assert 'test_metrics' in results
        assert 'prediction_stats' in results
        assert 'actual_stats' in results
        
        # Check that metrics are reasonable
        assert results['test_metrics']['mae'] > 0
        assert 0 <= results['test_metrics']['mape'] <= 1
    
    def test_confidence_scores(self):
        """Test confidence score calculation"""
        df = self.create_sample_data(200)
        forecaster = GradientBoostingForecaster(model_type='xgboost')
        
        # Train model
        forecaster.train(df)
        
        # Make predictions with confidence
        test_df = df.head(10)
        forecasts = forecaster.predict(test_df, return_confidence=True)
        
        # Check that all confidence scores are valid
        for forecast in forecasts:
            assert 0 <= forecast.confidence_score <= 1