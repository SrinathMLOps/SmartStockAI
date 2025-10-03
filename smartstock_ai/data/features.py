"""
Feature engineering pipeline for demand forecasting.
Extracts seasonal patterns, lag features, rolling statistics, and UK-specific features.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Optional


class FeatureEngineer:
    """Feature engineering for SKU demand forecasting."""
    
    # UK Bank Holidays 2024-2025 (simplified)
    UK_HOLIDAYS = [
        '2024-01-01', '2024-03-29', '2024-04-01', '2024-05-06', '2024-05-27',
        '2024-08-26', '2024-12-25', '2024-12-26',
        '2025-01-01', '2025-04-18', '2025-04-21', '2025-05-05', '2025-05-26',
        '2025-08-25', '2025-12-25', '2025-12-26'
    ]
    
    def __init__(self):
        """Initialize feature engineer."""
        self.uk_holidays = pd.to_datetime(self.UK_HOLIDAYS)
    
    def extract_seasonal_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract seasonal features from date column."""
        df = df.copy()
        # Handle both 'date' and 'Date' column names
        date_col = 'Date' if 'Date' in df.columns else 'date'
        df['date'] = pd.to_datetime(df[date_col])
        
        df['month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.dayofweek
        df['quarter'] = df['date'].dt.quarter
        df['week_of_year'] = df['date'].dt.isocalendar().week
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        df['is_month_start'] = df['date'].dt.is_month_start.astype(int)
        df['is_month_end'] = df['date'].dt.is_month_end.astype(int)
        
        return df
    
    def create_lag_features(self, df: pd.DataFrame, lags: List[int] = [1, 7, 14, 30]) -> pd.DataFrame:
        """Create lag features for demand."""
        df = df.copy()
        df = df.sort_values('date')
        
        for lag in lags:
            df[f'demand_lag_{lag}'] = df.groupby(['sku_id', 'warehouse_id'])['demand'].shift(lag)
        
        return df
    
    def create_rolling_statistics(self, df: pd.DataFrame, windows: List[int] = [7, 14, 30]) -> pd.DataFrame:
        """Create rolling statistics for demand."""
        df = df.copy()
        df = df.sort_values('date')
        
        for window in windows:
            df[f'demand_rolling_mean_{window}'] = df.groupby(['sku_id', 'warehouse_id'])['demand'].transform(
                lambda x: x.rolling(window=window, min_periods=1).mean()
            )
            df[f'demand_rolling_std_{window}'] = df.groupby(['sku_id', 'warehouse_id'])['demand'].transform(
                lambda x: x.rolling(window=window, min_periods=1).std()
            )
            df[f'demand_rolling_min_{window}'] = df.groupby(['sku_id', 'warehouse_id'])['demand'].transform(
                lambda x: x.rolling(window=window, min_periods=1).min()
            )
            df[f'demand_rolling_max_{window}'] = df.groupby(['sku_id', 'warehouse_id'])['demand'].transform(
                lambda x: x.rolling(window=window, min_periods=1).max()
            )
        
        return df
    
    def add_uk_holiday_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add UK-specific holiday features."""
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        
        # Check if date is a UK holiday
        df['is_uk_holiday'] = df['date'].isin(self.uk_holidays)
        
        # Days to next holiday
        def days_to_next_holiday(date):
            future_holidays = self.uk_holidays[self.uk_holidays > date]
            if len(future_holidays) > 0:
                return (future_holidays.min() - date).days
            return 365
        
        df['days_to_holiday'] = df['date'].apply(days_to_next_holiday)
        
        # Days since last holiday
        def days_since_last_holiday(date):
            past_holidays = self.uk_holidays[self.uk_holidays < date]
            if len(past_holidays) > 0:
                return (date - past_holidays.max()).days
            return 365
        
        df['days_since_holiday'] = df['date'].apply(days_since_last_holiday)
        
        return df
    
    def add_trend_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add trend and acceleration features."""
        df = df.copy()
        df = df.sort_values('date')
        
        # Calculate trend (first derivative)
        df['demand_trend'] = df.groupby(['sku_id', 'warehouse_id'])['demand'].diff()
        
        # Calculate acceleration (second derivative)
        df['demand_acceleration'] = df.groupby(['sku_id', 'warehouse_id'])['demand_trend'].diff()
        
        return df
    
    def calculate_seasonal_strength(self, df: pd.DataFrame) -> float:
        """Calculate seasonal strength metric (0-1)."""
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.month
        
        # Calculate variance within months vs total variance
        monthly_means = df.groupby('month')['demand'].mean()
        overall_mean = df['demand'].mean()
        
        between_variance = ((monthly_means - overall_mean) ** 2).sum()
        total_variance = ((df['demand'] - overall_mean) ** 2).sum()
        
        if total_variance == 0:
            return 0.0
        
        seasonal_strength = min(between_variance / total_variance, 1.0)
        return seasonal_strength
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply full feature engineering pipeline."""
        df = df.copy()
        
        # Extract seasonal patterns
        df = self.extract_seasonal_patterns(df)
        
        # Create lag features
        df = self.create_lag_features(df)
        
        # Create rolling statistics
        df = self.create_rolling_statistics(df)
        
        # Add UK holiday features
        df = self.add_uk_holiday_features(df)
        
        # Add trend features
        df = self.add_trend_features(df)
        
        # Fill NaN values in rolling features with forward fill
        rolling_cols = [col for col in df.columns if 'rolling' in col or 'lag' in col or 'trend' in col or 'acceleration' in col]
        df[rolling_cols] = df[rolling_cols].fillna(method='ffill').fillna(0)
        
        return df
