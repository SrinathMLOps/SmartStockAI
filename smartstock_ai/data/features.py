"""
Feature engineering pipeline for SmartStockAI
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import logging
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer

from config.config import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Feature engineering pipeline for demand forecasting"""
    
    def __init__(self):
        """Initialize feature engineer"""
        self.scalers = {}
        self.encoders = {}
        self.imputers = {}
        self.feature_names = []
        
    def create_time_features(self, df: pd.DataFrame, date_column: str = 'Date') -> pd.DataFrame:
        """Create time-based features from date column"""
        df_features = df.copy()
        
        # Ensure date column is datetime
        df_features[date_column] = pd.to_datetime(df_features[date_column])
        
        # Basic time features
        df_features['year'] = df_features[date_column].dt.year
        df_features['month'] = df_features[date_column].dt.month
        df_features['day'] = df_features[date_column].dt.day
        df_features['day_of_week'] = df_features[date_column].dt.dayofweek
        df_features['day_of_year'] = df_features[date_column].dt.dayofyear
        df_features['week_of_year'] = df_features[date_column].dt.isocalendar().week
        df_features['quarter'] = df_features[date_column].dt.quarter
        
        # Cyclical encoding for seasonal patterns
        df_features['month_sin'] = np.sin(2 * np.pi * df_features['month'] / 12)
        df_features['month_cos'] = np.cos(2 * np.pi * df_features['month'] / 12)
        df_features['day_of_week_sin'] = np.sin(2 * np.pi * df_features['day_of_week'] / 7)
        df_features['day_of_week_cos'] = np.cos(2 * np.pi * df_features['day_of_week'] / 7)
        df_features['day_of_year_sin'] = np.sin(2 * np.pi * df_features['day_of_year'] / 365)
        df_features['day_of_year_cos'] = np.cos(2 * np.pi * df_features['day_of_year'] / 365)
        
        # Weekend indicator
        df_features['is_weekend'] = (df_features['day_of_week'] >= 5).astype(int)
        
        # Month end/start indicators
        df_features['is_month_start'] = (df_features['day'] <= 3).astype(int)
        df_features['is_month_end'] = (df_features['day'] >= 28).astype(int)
        
        logger.info(f"Created {len([col for col in df_features.columns if col not in df.columns])} time features")
        
        return df_features    
def create_lag_features(self, df: pd.DataFrame, target_column: str = 'Order_Demand', 
                           group_columns: List[str] = None, lags: List[int] = None) -> pd.DataFrame:
        """Create lag features for time series forecasting"""
        if group_columns is None:
            group_columns = ['Product_Code', 'Warehouse']
        
        if lags is None:
            lags = [1, 2, 3, 7, 14, 30]  # 1-3 days, 1 week, 2 weeks, 1 month
        
        df_features = df.copy()
        df_features = df_features.sort_values(group_columns + ['Date'])
        
        for lag in lags:
            lag_col_name = f'{target_column}_lag_{lag}'
            df_features[lag_col_name] = df_features.groupby(group_columns)[target_column].shift(lag)
        
        logger.info(f"Created {len(lags)} lag features")
        
        return df_features
    
    def create_rolling_features(self, df: pd.DataFrame, target_column: str = 'Order_Demand',
                                group_columns: List[str] = None, windows: List[int] = None) -> pd.DataFrame:
        """Create rolling window statistics features"""
        if group_columns is None:
            group_columns = ['Product_Code', 'Warehouse']
        
        if windows is None:
            windows = [3, 7, 14, 30]  # 3 days, 1 week, 2 weeks, 1 month
        
        df_features = df.copy()
        df_features = df_features.sort_values(group_columns + ['Date'])
        
        for window in windows:
            # Rolling mean
            df_features[f'{target_column}_rolling_mean_{window}'] = (
                df_features.groupby(group_columns)[target_column]
                .rolling(window=window, min_periods=1)
                .mean()
                .reset_index(0, drop=True)
            )
            
            # Rolling standard deviation
            df_features[f'{target_column}_rolling_std_{window}'] = (
                df_features.groupby(group_columns)[target_column]
                .rolling(window=window, min_periods=1)
                .std()
                .reset_index(0, drop=True)
            )
            
            # Rolling min/max
            df_features[f'{target_column}_rolling_min_{window}'] = (
                df_features.groupby(group_columns)[target_column]
                .rolling(window=window, min_periods=1)
                .min()
                .reset_index(0, drop=True)
            )
            
            df_features[f'{target_column}_rolling_max_{window}'] = (
                df_features.groupby(group_columns)[target_column]
                .rolling(window=window, min_periods=1)
                .max()
                .reset_index(0, drop=True)
            )
        
        logger.info(f"Created rolling features for {len(windows)} window sizes")
        
        return df_features 
   def build_feature_pipeline(self, df: pd.DataFrame, target_column: str = 'Order_Demand',
                              include_external: bool = True, scale_features: bool = True) -> pd.DataFrame:
        """Complete feature engineering pipeline"""
        logger.info("Starting feature engineering pipeline...")
        
        # Start with input data
        df_features = df.copy()
        
        # 1. Time features
        df_features = self.create_time_features(df_features)
        
        # 2. Lag features
        df_features = self.create_lag_features(df_features, target_column)
        
        # 3. Rolling features
        df_features = self.create_rolling_features(df_features, target_column)
        
        # Store feature names for later use
        self.feature_names = [col for col in df_features.columns 
                             if col not in ['Product_Code', 'Warehouse', 'Product_Category', 'Date', target_column]]
        
        logger.info(f"Feature engineering completed. Created {len(self.feature_names)} features")
        
        return df_features


class FeatureSelector:
    """Feature selection utilities"""
    
    @staticmethod
    def select_features_by_correlation(df: pd.DataFrame, target_column: str, 
                                     threshold: float = 0.05) -> List[str]:
        """Select features based on correlation with target"""
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        feature_columns = [col for col in numeric_columns if col != target_column]
        
        correlations = df[feature_columns].corrwith(df[target_column]).abs()
        selected_features = correlations[correlations >= threshold].index.tolist()
        
        logger.info(f"Selected {len(selected_features)} features based on correlation threshold {threshold}")
        
        return selected_features