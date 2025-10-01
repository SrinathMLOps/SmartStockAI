"""
Data loading utilities for SmartStockAI
"""
import pandas as pd
import numpy as np
from typing import Optional, Dict, List, Tuple
from pathlib import Path
import logging
from datetime import datetime

from config.config import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Data loader for Historical Product Demand dataset"""
    
    def __init__(self, dataset_path: Optional[str] = None):
        """
        Initialize DataLoader
        
        Args:
            dataset_path: Path to the dataset CSV file
        """
        self.dataset_path = dataset_path or settings.dataset_path
        self.data = None
        
    def load_data(self) -> pd.DataFrame:
        """
        Load the historical product demand dataset
        
        Returns:
            DataFrame with loaded and validated data
        """
        try:
            logger.info(f"Loading dataset from {self.dataset_path}")
            
            # Load CSV data
            self.data = pd.read_csv(self.dataset_path)
            
            # Basic validation
            self._validate_data()
            
            # Clean and preprocess
            self.data = self._clean_data(self.data)
            
            logger.info(f"Successfully loaded {len(self.data)} records")
            logger.info(f"Date range: {self.data['Date'].min()} to {self.data['Date'].max()}")
            logger.info(f"Unique products: {self.data['Product_Code'].nunique()}")
            logger.info(f"Unique warehouses: {self.data['Warehouse'].nunique()}")
            
            return self.data
            
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def _validate_data(self) -> None:
        """Validate the loaded dataset"""
        required_columns = ['Product_Code', 'Warehouse', 'Product_Category', 'Date', 'Order_Demand']
        
        # Check if all required columns exist
        missing_columns = [col for col in required_columns if col not in self.data.columns]
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Check for empty dataset
        if len(self.data) == 0:
            raise ValueError("Dataset is empty")
        
        logger.info("Data validation passed")
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and preprocess the dataset
        
        Args:
            df: Raw dataframe
            
        Returns:
            Cleaned dataframe
        """
        df_clean = df.copy()
        
        # Convert Date column to datetime
        df_clean['Date'] = pd.to_datetime(df_clean['Date'])
        
        # Remove any trailing spaces from string columns
        string_columns = ['Product_Code', 'Warehouse', 'Product_Category']
        for col in string_columns:
            df_clean[col] = df_clean[col].astype(str).str.strip()
        
        # Ensure Order_Demand is numeric
        df_clean['Order_Demand'] = pd.to_numeric(df_clean['Order_Demand'], errors='coerce')
        
        # Remove rows with missing or invalid demand values
        initial_count = len(df_clean)
        df_clean = df_clean.dropna(subset=['Order_Demand'])
        df_clean = df_clean[df_clean['Order_Demand'] >= 0]  # Remove negative demands
        
        if len(df_clean) < initial_count:
            logger.warning(f"Removed {initial_count - len(df_clean)} rows with invalid demand values")
        
        # Sort by date for time series analysis
        df_clean = df_clean.sort_values(['Product_Code', 'Warehouse', 'Date'])
        
        return df_clean
    
    def get_data_summary(self) -> Dict:
        """
        Get summary statistics of the dataset
        
        Returns:
            Dictionary with summary statistics
        """
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        summary = {
            'total_records': len(self.data),
            'date_range': {
                'start': self.data['Date'].min().strftime('%Y-%m-%d'),
                'end': self.data['Date'].max().strftime('%Y-%m-%d')
            },
            'unique_products': self.data['Product_Code'].nunique(),
            'unique_warehouses': self.data['Warehouse'].nunique(),
            'unique_categories': self.data['Product_Category'].nunique(),
            'demand_stats': {
                'mean': float(self.data['Order_Demand'].mean()),
                'median': float(self.data['Order_Demand'].median()),
                'std': float(self.data['Order_Demand'].std()),
                'min': float(self.data['Order_Demand'].min()),
                'max': float(self.data['Order_Demand'].max())
            },
            'warehouses': list(self.data['Warehouse'].unique()),
            'categories': list(self.data['Product_Category'].unique())
        }
        
        return summary
    
    def get_product_data(self, product_code: str, warehouse: Optional[str] = None) -> pd.DataFrame:
        """
        Get data for a specific product
        
        Args:
            product_code: Product code to filter
            warehouse: Optional warehouse filter
            
        Returns:
            Filtered dataframe
        """
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        filtered_data = self.data[self.data['Product_Code'] == product_code]
        
        if warehouse:
            filtered_data = filtered_data[filtered_data['Warehouse'] == warehouse]
        
        return filtered_data.sort_values('Date')
    
    def get_warehouse_data(self, warehouse: str) -> pd.DataFrame:
        """
        Get all data for a specific warehouse
        
        Args:
            warehouse: Warehouse identifier
            
        Returns:
            Filtered dataframe
        """
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        return self.data[self.data['Warehouse'] == warehouse].sort_values(['Product_Code', 'Date'])


class DataQualityChecker:
    """Data quality validation utilities"""
    
    @staticmethod
    def check_missing_values(df: pd.DataFrame) -> Dict:
        """Check for missing values in the dataset"""
        missing_stats = {}
        for column in df.columns:
            missing_count = df[column].isnull().sum()
            missing_percentage = (missing_count / len(df)) * 100
            missing_stats[column] = {
                'count': int(missing_count),
                'percentage': round(missing_percentage, 2)
            }
        return missing_stats
    
    @staticmethod
    def detect_outliers(df: pd.DataFrame, column: str = 'Order_Demand') -> Dict:
        """Detect outliers using IQR method"""
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
        
        return {
            'outlier_count': len(outliers),
            'outlier_percentage': round((len(outliers) / len(df)) * 100, 2),
            'bounds': {
                'lower': float(lower_bound),
                'upper': float(upper_bound)
            },
            'outlier_values': outliers[column].tolist()
        }
    
    @staticmethod
    def check_data_gaps(df: pd.DataFrame, product_code: str, warehouse: str) -> List[Dict]:
        """Check for gaps in time series data for a specific product-warehouse combination"""
        product_data = df[(df['Product_Code'] == product_code) & (df['Warehouse'] == warehouse)]
        
        if len(product_data) < 2:
            return []
        
        product_data = product_data.sort_values('Date')
        dates = product_data['Date'].dt.date
        
        gaps = []
        for i in range(1, len(dates)):
            gap_days = (dates.iloc[i] - dates.iloc[i-1]).days
            if gap_days > 7:  # Consider gaps > 7 days as significant
                gaps.append({
                    'start_date': dates.iloc[i-1].strftime('%Y-%m-%d'),
                    'end_date': dates.iloc[i].strftime('%Y-%m-%d'),
                    'gap_days': gap_days
                })
        
        return gaps