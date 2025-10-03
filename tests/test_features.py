"""
Unit tests for feature engineering pipeline.
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from smartstock_ai.data.features import FeatureEngineer


class TestFeatureEngineer:
    """Test feature engineering pipeline."""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample historical demand data."""
        dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
        data = pd.DataFrame({
            'date': dates,
            'sku_id': 'SKU001',
            'warehouse_id': 'WH001',
            'demand': np.random.randint(50, 200, len(dates))
        })
        return data
    
    def test_extract_seasonal_patterns(self, sample_data):
        """Test seasonal pattern extraction."""
        engineer = FeatureEngineer()
        features = engineer.extract_seasonal_patterns(sample_data)
        
        assert 'month' in features.columns
        assert 'day_of_week' in features.columns
        assert 'quarter' in features.columns
        assert 'is_weekend' in features.columns
        assert features['month'].min() >= 1
        assert features['month'].max() <= 12
    
    def test_create_lag_features(self, sample_data):
        """Test lag feature creation."""
        engineer = FeatureEngineer()
        features = engineer.create_lag_features(sample_data, lags=[1, 7, 14])
        
        assert 'demand_lag_1' in features.columns
        assert 'demand_lag_7' in features.columns
        assert 'demand_lag_14' in features.columns
        assert features['demand_lag_1'].isna().sum() == 1
        assert features['demand_lag_7'].isna().sum() == 7
    
    def test_rolling_statistics(self, sample_data):
        """Test rolling statistics calculation."""
        engineer = FeatureEngineer()
        features = engineer.create_rolling_statistics(sample_data, windows=[7, 14, 30])
        
        assert 'demand_rolling_mean_7' in features.columns
        assert 'demand_rolling_std_7' in features.columns
        assert 'demand_rolling_mean_14' in features.columns
        assert 'demand_rolling_mean_30' in features.columns
        assert features['demand_rolling_mean_7'].notna().sum() > 0
    
    def test_uk_holiday_features(self, sample_data):
        """Test UK holiday feature integration."""
        engineer = FeatureEngineer()
        features = engineer.add_uk_holiday_features(sample_data)
        
        assert 'is_uk_holiday' in features.columns
        assert 'days_to_holiday' in features.columns
        assert features['is_uk_holiday'].dtype == bool
        assert features['is_uk_holiday'].sum() > 0  # Should have some holidays
    
    def test_full_pipeline(self, sample_data):
        """Test complete feature engineering pipeline."""
        engineer = FeatureEngineer()
        features = engineer.transform(sample_data)
        
        # Check all feature types are present
        assert 'month' in features.columns
        assert 'demand_lag_1' in features.columns
        assert 'demand_rolling_mean_7' in features.columns
        assert 'is_uk_holiday' in features.columns
        
        # Verify no infinite values
        assert not np.isinf(features.select_dtypes(include=[np.number])).any().any()
    
    def test_handle_missing_data(self):
        """Test handling of missing data in features."""
        data = pd.DataFrame({
            'date': pd.date_range(start='2024-01-01', periods=10),
            'sku_id': 'SKU001',
            'warehouse_id': 'WH001',
            'demand': [100, np.nan, 120, 130, np.nan, 150, 160, 170, 180, 190]
        })
        
        engineer = FeatureEngineer()
        features = engineer.transform(data)
        
        # Should handle NaN values gracefully
        assert features is not None
        assert len(features) == len(data)
    
    def test_seasonal_strength_calculation(self, sample_data):
        """Test seasonal strength metric calculation."""
        engineer = FeatureEngineer()
        strength = engineer.calculate_seasonal_strength(sample_data)
        
        assert 0 <= strength <= 1
        assert isinstance(strength, float)
    
    def test_trend_features(self, sample_data):
        """Test trend feature extraction."""
        engineer = FeatureEngineer()
        features = engineer.add_trend_features(sample_data)
        
        assert 'demand_trend' in features.columns
        assert 'demand_acceleration' in features.columns
