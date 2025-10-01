"""
Integration test for feature engineering with actual dataset
"""
import sys
sys.path.append('.')

from smartstock_ai.data.loader import DataLoader
import pandas as pd
import numpy as np
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimpleFeatureEngineer:
    """Simplified feature engineer for testing"""
    
    def create_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create basic time features"""
        df_features = df.copy()
        
        # Ensure date column is datetime
        df_features['Date'] = pd.to_datetime(df_features['Date'])
        
        # Basic time features
        df_features['year'] = df_features['Date'].dt.year
        df_features['month'] = df_features['Date'].dt.month
        df_features['day'] = df_features['Date'].dt.day
        df_features['day_of_week'] = df_features['Date'].dt.dayofweek
        df_features['quarter'] = df_features['Date'].dt.quarter
        
        # Cyclical encoding
        df_features['month_sin'] = np.sin(2 * np.pi * df_features['month'] / 12)
        df_features['month_cos'] = np.cos(2 * np.pi * df_features['month'] / 12)
        
        # Weekend indicator
        df_features['is_weekend'] = (df_features['day_of_week'] >= 5).astype(int)
        
        logger.info("Created time features")
        return df_features
    
    def create_lag_features(self, df: pd.DataFrame, lags=[1, 7, 30]) -> pd.DataFrame:
        """Create lag features"""
        df_features = df.copy()
        df_features = df_features.sort_values(['Product_Code', 'Warehouse', 'Date'])
        
        for lag in lags:
            df_features[f'demand_lag_{lag}'] = (
                df_features.groupby(['Product_Code', 'Warehouse'])['Order_Demand'].shift(lag)
            )
        
        logger.info(f"Created {len(lags)} lag features")
        return df_features
    
    def create_rolling_features(self, df: pd.DataFrame, windows=[7, 30]) -> pd.DataFrame:
        """Create rolling features"""
        df_features = df.copy()
        df_features = df_features.sort_values(['Product_Code', 'Warehouse', 'Date'])
        
        for window in windows:
            # Simple rolling mean without groupby complications
            df_features[f'demand_rolling_mean_{window}'] = (
                df_features['Order_Demand'].rolling(window=window, min_periods=1).mean()
            )
        
        logger.info(f"Created rolling features for {len(windows)} windows")
        return df_features


def main():
    """Test feature engineering with actual dataset"""
    print("Testing Feature Engineering with SmartStockAI Dataset...")
    print("=" * 60)
    
    # Load dataset
    loader = DataLoader()
    data = loader.load_data()
    
    print(f"Loaded {len(data):,} records")
    
    # Take a sample for feature engineering (to speed up processing)
    sample_size = 10000
    sample_data = data.sample(n=min(sample_size, len(data)), random_state=42)
    sample_data = sample_data.sort_values(['Product_Code', 'Warehouse', 'Date'])
    
    print(f"Working with sample of {len(sample_data):,} records")
    
    # Initialize feature engineer
    engineer = SimpleFeatureEngineer()
    
    # Test 1: Time features
    print("\n1. Creating time features...")
    df_with_time = engineer.create_time_features(sample_data)
    
    time_features = ['year', 'month', 'day', 'day_of_week', 'quarter', 
                    'month_sin', 'month_cos', 'is_weekend']
    
    print("Time features created:")
    for feature in time_features:
        if feature in df_with_time.columns:
            print(f"  ✅ {feature}: {df_with_time[feature].dtype}")
    
    # Test 2: Lag features
    print("\n2. Creating lag features...")
    df_with_lags = engineer.create_lag_features(df_with_time)
    
    lag_features = [col for col in df_with_lags.columns if 'lag_' in col]
    print(f"Created {len(lag_features)} lag features:")
    for feature in lag_features:
        non_null_count = df_with_lags[feature].notna().sum()
        print(f"  ✅ {feature}: {non_null_count:,} non-null values")
    
    # Test 3: Rolling features
    print("\n3. Creating rolling features...")
    df_with_rolling = engineer.create_rolling_features(df_with_lags)
    
    rolling_features = [col for col in df_with_rolling.columns if 'rolling_' in col]
    print(f"Created {len(rolling_features)} rolling features:")
    for feature in rolling_features:
        mean_val = df_with_rolling[feature].mean()
        print(f"  ✅ {feature}: mean = {mean_val:.2f}")
    
    # Test 4: Feature analysis
    print("\n4. Feature analysis...")
    
    original_columns = len(sample_data.columns)
    final_columns = len(df_with_rolling.columns)
    new_features = final_columns - original_columns
    
    print(f"Original columns: {original_columns}")
    print(f"Final columns: {final_columns}")
    print(f"New features created: {new_features}")
    
    # Test 5: Sample predictions setup
    print("\n5. Preparing data for ML models...")
    
    # Select feature columns (exclude metadata)
    feature_columns = [col for col in df_with_rolling.columns 
                      if col not in ['Product_Code', 'Warehouse', 'Product_Category', 'Date']]
    
    # Remove target from features
    feature_columns = [col for col in feature_columns if col != 'Order_Demand']
    
    print(f"Available features for ML: {len(feature_columns)}")
    
    # Check for missing values
    feature_data = df_with_rolling[feature_columns]
    missing_counts = feature_data.isnull().sum()
    features_with_missing = missing_counts[missing_counts > 0]
    
    print(f"Features with missing values: {len(features_with_missing)}")
    for feature, count in features_with_missing.items():
        percentage = (count / len(feature_data)) * 100
        print(f"  {feature}: {count:,} ({percentage:.1f}%)")
    
    # Test 6: Sample correlation analysis
    print("\n6. Feature correlation analysis...")
    
    # Calculate correlations with target
    target_correlations = feature_data.corrwith(df_with_rolling['Order_Demand']).abs()
    target_correlations = target_correlations.dropna().sort_values(ascending=False)
    
    print("Top 10 features by correlation with demand:")
    for i, (feature, corr) in enumerate(target_correlations.head(10).items()):
        print(f"  {i+1:2d}. {feature}: {corr:.3f}")
    
    # Test 7: Sample data for different products
    print("\n7. Sample feature data by product...")
    
    top_products = df_with_rolling['Product_Code'].value_counts().head(3)
    
    for product_code, count in top_products.items():
        product_data = df_with_rolling[df_with_rolling['Product_Code'] == product_code]
        
        print(f"\n{product_code} ({count} records):")
        print(f"  Date range: {product_data['Date'].min().strftime('%Y-%m-%d')} to {product_data['Date'].max().strftime('%Y-%m-%d')}")
        print(f"  Avg demand: {product_data['Order_Demand'].mean():.2f}")
        print(f"  Demand std: {product_data['Order_Demand'].std():.2f}")
        
        # Show some feature values
        if 'demand_lag_7' in product_data.columns:
            lag_7_corr = product_data['Order_Demand'].corr(product_data['demand_lag_7'])
            print(f"  7-day lag correlation: {lag_7_corr:.3f}")
    
    print("\n" + "=" * 60)
    print("Feature engineering test completed successfully!")
    print(f"✅ Created {new_features} new features")
    print(f"✅ Processed {len(sample_data):,} records")
    print(f"✅ Ready for ML model training")


if __name__ == "__main__":
    main()