"""
Unit tests for data loading utilities
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime
import tempfile
import os

from smartstock_ai.data.loader import DataLoader, DataQualityChecker


class TestDataLoader:
    """Test cases for DataLoader class"""
    
    def create_sample_data(self) -> str:
        """Create a temporary CSV file with sample data for testing"""
        sample_data = """Product_Code,Warehouse,Product_Category,Date,Order_Demand
Product_001,Whse_A,Category_001,2023/1/1,100
Product_001,Whse_A,Category_001,2023/1/2,150
Product_002,Whse_B,Category_002,2023/1/1,200
Product_002,Whse_B,Category_002,2023/1/3,250
Product_001,Whse_A,Category_001,2023/1/4,120"""
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        temp_file.write(sample_data)
        temp_file.close()
        
        return temp_file.name
    
    def test_load_data_success(self):
        """Test successful data loading"""
        temp_file = self.create_sample_data()
        
        try:
            loader = DataLoader(temp_file)
            data = loader.load_data()
            
            # Check data structure
            assert len(data) == 5
            assert list(data.columns) == ['Product_Code', 'Warehouse', 'Product_Category', 'Date', 'Order_Demand']
            
            # Check data types
            assert pd.api.types.is_datetime64_any_dtype(data['Date'])
            assert pd.api.types.is_numeric_dtype(data['Order_Demand'])
            
        finally:
            os.unlink(temp_file)
    
    def test_data_validation(self):
        """Test data validation with missing columns"""
        # Create invalid data
        invalid_data = """Product_Code,Warehouse,Date,Order_Demand
Product_001,Whse_A,2023/1/1,100"""
        
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        temp_file.write(invalid_data)
        temp_file.close()
        
        try:
            loader = DataLoader(temp_file.name)
            with pytest.raises(ValueError, match="Missing required columns"):
                loader.load_data()
        finally:
            os.unlink(temp_file.name)
    
    def test_get_data_summary(self):
        """Test data summary generation"""
        temp_file = self.create_sample_data()
        
        try:
            loader = DataLoader(temp_file)
            loader.load_data()
            summary = loader.get_data_summary()
            
            # Check summary structure
            assert 'total_records' in summary
            assert 'date_range' in summary
            assert 'unique_products' in summary
            assert 'demand_stats' in summary
            
            # Check values
            assert summary['total_records'] == 5
            assert summary['unique_products'] == 2
            assert summary['unique_warehouses'] == 2
            
        finally:
            os.unlink(temp_file)
    
    def test_get_product_data(self):
        """Test filtering data by product"""
        temp_file = self.create_sample_data()
        
        try:
            loader = DataLoader(temp_file)
            loader.load_data()
            
            # Get data for specific product
            product_data = loader.get_product_data('Product_001')
            assert len(product_data) == 3
            assert all(product_data['Product_Code'] == 'Product_001')
            
            # Get data for specific product and warehouse
            product_warehouse_data = loader.get_product_data('Product_001', 'Whse_A')
            assert len(product_warehouse_data) == 3
            assert all(product_warehouse_data['Warehouse'] == 'Whse_A')
            
        finally:
            os.unlink(temp_file)
    
    def test_get_warehouse_data(self):
        """Test filtering data by warehouse"""
        temp_file = self.create_sample_data()
        
        try:
            loader = DataLoader(temp_file)
            loader.load_data()
            
            warehouse_data = loader.get_warehouse_data('Whse_A')
            assert len(warehouse_data) == 3
            assert all(warehouse_data['Warehouse'] == 'Whse_A')
            
        finally:
            os.unlink(temp_file)


class TestDataQualityChecker:
    """Test cases for DataQualityChecker class"""
    
    def create_test_dataframe(self) -> pd.DataFrame:
        """Create test dataframe with known quality issues"""
        return pd.DataFrame({
            'Product_Code': ['P001', 'P002', None, 'P003', 'P004'],
            'Order_Demand': [100, 200, 150, 1000, 50],  # 1000 is outlier
            'Date': pd.to_datetime(['2023-01-01', '2023-01-02', '2023-01-03', '2023-01-04', '2023-01-05'])
        })
    
    def test_check_missing_values(self):
        """Test missing value detection"""
        df = self.create_test_dataframe()
        missing_stats = DataQualityChecker.check_missing_values(df)
        
        # Check Product_Code has 1 missing value (20%)
        assert missing_stats['Product_Code']['count'] == 1
        assert missing_stats['Product_Code']['percentage'] == 20.0
        
        # Check Order_Demand has no missing values
        assert missing_stats['Order_Demand']['count'] == 0
        assert missing_stats['Order_Demand']['percentage'] == 0.0
    
    def test_detect_outliers(self):
        """Test outlier detection using IQR method"""
        df = self.create_test_dataframe()
        outlier_stats = DataQualityChecker.detect_outliers(df, 'Order_Demand')
        
        # Should detect 1000 as outlier
        assert outlier_stats['outlier_count'] == 1
        assert 1000 in outlier_stats['outlier_values']
    
    def test_check_data_gaps(self):
        """Test data gap detection"""
        # Create data with gaps
        df = pd.DataFrame({
            'Product_Code': ['P001', 'P001', 'P001'],
            'Warehouse': ['W001', 'W001', 'W001'],
            'Date': pd.to_datetime(['2023-01-01', '2023-01-02', '2023-01-15'])  # 13-day gap
        })
        
        gaps = DataQualityChecker.check_data_gaps(df, 'P001', 'W001')
        
        # Should detect one gap
        assert len(gaps) == 1
        assert gaps[0]['gap_days'] == 13