"""
Unit tests for feature engineering pipeline
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from smartstock_ai.data.features import FeatureEngineer, FeatureSelector


class TestFeatureEngineer:
    """Test cases for FeatureEngineer class"""
    
    def create_sample_data(self) -> pd.DataFrame:
        """Create sample data for testing"""
        dates = pd.date_range('2023-01-01', periods=30, freq='D')
        
        data = []
        for i, date in enumerate(dates):
            data.append({
                'Product_Code': 'SKU_001',
                'Warehouse': 'Whse_A',
                'Product_Category': 'Category_001',
                'Date': date,
                'Order_Demand': 100 + i * 2 + np.random.normal(0, 10)  # Trend + noise
            })
        
        return pd.DataFrame(data)
    
    def test_create_time_features(self):
        """Test time feature creation"""
        df = self.create_sample_data()
        engineer = FeatureEngineer()
        
        df_features = engineer.create_time_features(df)
        
        # Check that time features were created
        expected_features = ['year', 'month', 'day', 'day_of_week', 'day_of_year', 
                           'week_of_year', 'quarter', 'month_sin', 'month_cos',
                           'day_of_week_sin', 'day_of_week_cos', 'is_weekend']
        
        for feature in expected_features:
            assert feature in df_features.columns
        
        # Check cyclical encoding ranges
        assert df_features['month_sin'].between(-1, 1).all()
        assert df_features['month_cos'].between(-1, 1).all()
        
        # Check weekend indicator
        assert df_features['is_weekend'].isin([0, 1]).all()
    
    def test_create_lag_features(self):
        """Test lag feature creation"""
        df = self.create_sample_data()
        engineer = FeatureEngineer()
        
        lags = [1, 2, 3]
        df_features = engineer.create_lag_features(df, lags=lags)
        
        # Check that lag features were created
        for lag in lags:
            assert f'Order_Demand_lag_{lag}' in df_features.columns
        
        # Check that first lag values are NaN (as expected)
        assert pd.isna(df_features['Order_Demand_lag_1'].iloc[0])
        
        # Check that lag values are correct
        assert df_features['Order_Demand_lag_1'].iloc[1] == df_features['Order_Demand'].iloc[0]
    
    def test_create_rolling_features(self):
        """Test rolling feature creation"""
        df = self.create_sample_data()
        engineer = FeatureEngineer()
        
        windows = [3, 7]
        df_features = engineer.create_rolling_features(df, windows=windows)
        
        # Check that rolling features were created
        for window in windows:
            assert f'Order_Demand_rolling_mean_{window}' in df_features.columns
            assert f'Order_Demand_rolling_std_{window}' in df_features.columns
            assert f'Order_Demand_rolling_min_{window}' in df_features.columns
            assert f'Order_Demand_rolling_max_{window}' in df_features.columns
    
    def test_create_seasonal_features(self):
        """Test seasonal feature creation"""
        df = self.create_sample_data()
        engineer = FeatureEngineer()
        
        # First create time features (needed for seasonal features)
        df = engineer.create_time_features(df)
        df_features = engineer.create_seasonal_features(df)
        
        # Check that seasonal features were created
        expected_features = ['monthly_seasonality', 'dow_seasonality', 'quarterly_seasonality']
        for feature in expected_features:
            assert feature in df_features.columns
    
    def test_create_product_features(self):
        """Test product feature creation"""
        df = self.create_sample_data()
        engineer = FeatureEngineer()
        
        df_features = engineer.create_product_features(df)
        
        # Check that product features were created
        expected_features = ['product_category_encoded', 'product_age_days', 
                           'product_total_demand', 'product_demand_cv']
        
        for feature in expected_features:
            assert feature in df_features.columns
        
        # Check that encoder was stored
        assert 'product_category' in engineer.encoders
    
    def test_create_warehouse_features(self):
        """Test warehouse feature creation"""
        df = self.create_sample_data()
        engineer = FeatureEngineer()
        
        df_features = engineer.create_warehouse_features(df)
        
        # Check that warehouse features were created
        expected_features = ['warehouse_encoded', 'warehouse_total_demand', 
                           'warehouse_sku_count', 'warehouse_avg_demand_per_sku']
        
        for feature in expected_features:
            assert feature in df_features.columns
        
        # Check that encoder was stored
        assert 'warehouse' in engineer.encoders
    
    def test_create_external_features(self):
        """Test external feature creation"""
        df = self.create_sample_data()
        engineer = FeatureEngineer()
        
        # First create time features (needed for external features)
        df = engineer.create_time_features(df)
        df_features = engineer.create_external_features(df)
        
        # Check that external features were created
        expected_features = ['is_christmas_season', 'is_new_year', 'is_easter_season',
                           'is_summer_holiday', 'weather_impact', 'brexit_period']
        
        for feature in expected_features:
            assert feature in df_features.columns
    
    def test_handle_missing_values(self):
        """Test missing value handling"""
        df = self.create_sample_data()
        
        # Introduce some missing values
        df.loc[5:10, 'Order_Demand'] = np.nan
        
        engineer = FeatureEngineer()
        df_imputed = engineer.handle_missing_values(df)
        
        # Check that missing values were filled
        assert not df_imputed['Order_Demand'].isnull().any()
    
    def test_build_feature_pipeline(self):
        """Test complete feature pipeline"""
        df = self.create_sample_data()
        engineer = FeatureEngineer()
        
        df_features = engineer.build_feature_pipeline(df)
        
        # Check that pipeline created many features
        original_columns = len(df.columns)
        new_columns = len(df_features.columns)
        
        assert new_columns > original_columns
        assert len(engineer.feature_names) > 0
        
        # Check that no missing values remain in feature columns
        feature_data = df_features[engineer.feature_names]
        assert not feature_data.isnull().any().any()


class TestFeatureSelector:
    """Test cases for FeatureSelector class"""
    
    def create_sample_data_with_correlation(self) -> pd.DataFrame:
        """Create sample data with known correlations"""
        np.random.seed(42)
        n_samples = 100
        
        # Create target variable
        target = np.random.normal(0, 1, n_samples)
        
        # Create features with different correlation levels
        high_corr_feature = target + np.random.normal(0, 0.1, n_samples)  # High correlation
        medium_corr_feature = 0.5 * target + np.random.normal(0, 0.5, n_samples)  # Medium correlation
        low_corr_feature = np.random.normal(0, 1, n_samples)  # Low correlation
        
        # Create highly correlated features (multicollinearity)
        duplicate_feature = high_corr_feature + np.random.normal(0, 0.01, n_samples)
        
        return pd.DataFrame({
            'target': target,
            'high_corr': high_corr_feature,
            'medium_corr': medium_corr_feature,
            'low_corr': low_corr_feature,
            'duplicate': duplicate_feature
        })
    
    def test_select_features_by_correlation(self):
        """Test feature selection by correlation"""
        df = self.create_sample_data_with_correlation()
        
        # Select features with correlation > 0.3
        selected_features = FeatureSelector.select_features_by_correlation(
            df, 'target', threshold=0.3
        )
        
        # Should select high and medium correlation features
        assert 'high_corr' in selected_features
        assert 'medium_corr' in selected_features
        assert 'low_corr' not in selected_features
    
    def test_remove_highly_correlated_features(self):
        """Test removal of highly correlated features"""
        df = self.create_sample_data_with_correlation()
        
        # Remove features with correlation > 0.9
        features_to_keep = FeatureSelector.remove_highly_correlated_features(
            df, threshold=0.9
        )
        
        # Should keep one of the highly correlated pair
        highly_corr_features = ['high_corr', 'duplicate']
        kept_highly_corr = [f for f in features_to_keep if f in highly_corr_features]
        
        # Should keep only one of the highly correlated features
        assert len(kept_highly_corr) == 1