"""
Unit tests for data models
"""
import pytest
import pandas as pd
from datetime import datetime, timedelta
from smartstock_ai.data.models import (
    SKUForecast, HistoricalDemand, ModelMetrics, StockAlert, WarehouseMetrics,
    ForecastType, AlertLevel, DataModelFactory, DataModelValidator
)


class TestSKUForecast:
    """Test cases for SKUForecast model"""
    
    def test_valid_forecast_creation(self):
        """Test creating a valid SKU forecast"""
        forecast = SKUForecast(
            sku_id="SKU_001",
            warehouse_id="Whse_A",
            forecast_date=datetime.now(),
            predicted_demand=100.0,
            confidence_score=0.85,
            model_version="v1.0",
            forecast_type=ForecastType.SHORT_TERM
        )
        
        assert forecast.sku_id == "SKU_001"
        assert forecast.warehouse_id == "Whse_A"
        assert forecast.predicted_demand == 100.0
        assert forecast.confidence_score == 0.85
        assert forecast.is_high_confidence()
    
    def test_invalid_confidence_score(self):
        """Test validation with invalid confidence score"""
        with pytest.raises(ValueError, match="Confidence score must be between 0 and 1"):
            SKUForecast(
                sku_id="SKU_001",
                warehouse_id="Whse_A",
                forecast_date=datetime.now(),
                predicted_demand=100.0,
                confidence_score=1.5,  # Invalid
                model_version="v1.0",
                forecast_type=ForecastType.SHORT_TERM
            )
    
    def test_negative_demand(self):
        """Test validation with negative demand"""
        with pytest.raises(ValueError, match="Predicted demand cannot be negative"):
            SKUForecast(
                sku_id="SKU_001",
                warehouse_id="Whse_A",
                forecast_date=datetime.now(),
                predicted_demand=-50.0,  # Invalid
                confidence_score=0.8,
                model_version="v1.0",
                forecast_type=ForecastType.SHORT_TERM
            )
    
    def test_empty_sku_id(self):
        """Test validation with empty SKU ID"""
        with pytest.raises(ValueError, match="SKU ID must be a non-empty string"):
            SKUForecast(
                sku_id="",  # Invalid
                warehouse_id="Whse_A",
                forecast_date=datetime.now(),
                predicted_demand=100.0,
                confidence_score=0.8,
                model_version="v1.0",
                forecast_type=ForecastType.SHORT_TERM
            )
    
    def test_to_dict_conversion(self):
        """Test converting forecast to dictionary"""
        forecast_date = datetime(2023, 1, 1, 12, 0, 0)
        forecast = SKUForecast(
            sku_id="SKU_001",
            warehouse_id="Whse_A",
            forecast_date=forecast_date,
            predicted_demand=100.0,
            confidence_score=0.85,
            model_version="v1.0",
            forecast_type=ForecastType.SHORT_TERM
        )
        
        result = forecast.to_dict()
        
        assert result['sku_id'] == "SKU_001"
        assert result['warehouse_id'] == "Whse_A"
        assert result['predicted_demand'] == 100.0
        assert result['confidence_score'] == 0.85
        assert result['forecast_type'] == "short_term"


class TestHistoricalDemand:
    """Test cases for HistoricalDemand model"""
    
    def test_valid_historical_demand(self):
        """Test creating valid historical demand record"""
        demand = HistoricalDemand(
            sku_id="SKU_001",
            warehouse_id="Whse_A",
            date=datetime(2023, 1, 1),
            actual_demand=150,
            product_category="Category_001"
        )
        
        assert demand.sku_id == "SKU_001"
        assert demand.actual_demand == 150
        assert demand.get_day_of_week() == 6  # Sunday
        assert demand.get_month() == 1
        assert demand.get_quarter() == 1
    
    def test_seasonal_factors(self):
        """Test adding seasonal factors"""
        demand = HistoricalDemand(
            sku_id="SKU_001",
            warehouse_id="Whse_A",
            date=datetime(2023, 1, 1),
            actual_demand=150,
            product_category="Category_001"
        )
        
        demand.add_seasonal_factor("holiday_effect", 1.2)
        demand.add_seasonal_factor("weather_impact", 0.9)
        
        assert demand.seasonal_factors["holiday_effect"] == 1.2
        assert demand.seasonal_factors["weather_impact"] == 0.9
    
    def test_negative_actual_demand(self):
        """Test validation with negative actual demand"""
        with pytest.raises(ValueError, match="Actual demand cannot be negative"):
            HistoricalDemand(
                sku_id="SKU_001",
                warehouse_id="Whse_A",
                date=datetime(2023, 1, 1),
                actual_demand=-10,  # Invalid
                product_category="Category_001"
            )


class TestModelMetrics:
    """Test cases for ModelMetrics model"""
    
    def test_valid_model_metrics(self):
        """Test creating valid model metrics"""
        metrics = ModelMetrics(
            model_id="model_001",
            model_type=ForecastType.SHORT_TERM,
            accuracy_score=0.85,
            mae=50.0,
            mape=0.15,
            rmse=75.0,
            training_cost=100.0,
            inference_cost=10.0,
            training_duration_minutes=30.0
        )
        
        assert metrics.model_id == "model_001"
        assert metrics.accuracy_score == 0.85
        assert metrics.is_performance_acceptable()
    
    def test_roi_calculation(self):
        """Test ROI calculation"""
        metrics = ModelMetrics(
            model_id="model_001",
            model_type=ForecastType.SHORT_TERM,
            accuracy_score=0.85,
            mae=50.0,
            mape=0.15,
            rmse=75.0,
            training_cost=100.0,
            inference_cost=10.0,
            training_duration_minutes=30.0
        )
        
        # Cost savings of 200, total cost of 110, ROI should be (200-110)/110 = 0.818
        roi = metrics.calculate_roi(200.0)
        assert abs(roi - 0.8181818181818182) < 0.001
    
    def test_invalid_accuracy_score(self):
        """Test validation with invalid accuracy score"""
        with pytest.raises(ValueError, match="Accuracy score must be between 0 and 1"):
            ModelMetrics(
                model_id="model_001",
                model_type=ForecastType.SHORT_TERM,
                accuracy_score=1.5,  # Invalid
                mae=50.0,
                mape=0.15,
                rmse=75.0,
                training_cost=100.0,
                inference_cost=10.0,
                training_duration_minutes=30.0
            )


class TestStockAlert:
    """Test cases for StockAlert model"""
    
    def test_valid_stock_alert(self):
        """Test creating valid stock alert"""
        alert = StockAlert(
            sku_id="SKU_001",
            warehouse_id="Whse_A",
            alert_type="stockout",
            alert_level=AlertLevel.HIGH,
            current_stock=10.0,
            predicted_demand=100.0,
            recommended_action="Reorder immediately",
            confidence_score=0.9,
            cost_impact=500.0
        )
        
        assert alert.sku_id == "SKU_001"
        assert alert.alert_type == "stockout"
        assert alert.is_urgent()
    
    def test_non_urgent_alert(self):
        """Test non-urgent alert"""
        alert = StockAlert(
            sku_id="SKU_001",
            warehouse_id="Whse_A",
            alert_type="replenishment",
            alert_level=AlertLevel.LOW,
            current_stock=50.0,
            predicted_demand=30.0,
            recommended_action="Monitor stock levels",
            confidence_score=0.6,
            cost_impact=None
        )
        
        assert not alert.is_urgent()


class TestWarehouseMetrics:
    """Test cases for WarehouseMetrics model"""
    
    def test_valid_warehouse_metrics(self):
        """Test creating valid warehouse metrics"""
        metrics = WarehouseMetrics(
            warehouse_id="Whse_A",
            total_skus=1000,
            active_skus=800,
            avg_forecast_accuracy=0.85,
            total_demand_volume=50000.0,
            stockout_incidents=5,
            overstock_incidents=3,
            cost_savings=10000.0
        )
        
        assert metrics.warehouse_id == "Whse_A"
        assert metrics.get_sku_utilization_rate() == 0.8
        assert metrics.get_incident_rate() == 0.01  # (5+3)/800
    
    def test_invalid_sku_counts(self):
        """Test validation with invalid SKU counts"""
        with pytest.raises(ValueError, match="Active SKUs cannot exceed total SKUs"):
            WarehouseMetrics(
                warehouse_id="Whse_A",
                total_skus=100,
                active_skus=150,  # Invalid - more than total
                avg_forecast_accuracy=0.85,
                total_demand_volume=50000.0,
                stockout_incidents=5,
                overstock_incidents=3,
                cost_savings=10000.0
            )


class TestDataModelFactory:
    """Test cases for DataModelFactory"""
    
    def test_create_historical_demand_from_df(self):
        """Test creating HistoricalDemand from DataFrame row"""
        df_row = pd.Series({
            'Product_Code': 'SKU_001',
            'Warehouse': 'Whse_A',
            'Date': '2023-01-01',
            'Order_Demand': 150,
            'Product_Category': 'Category_001'
        })
        
        demand = DataModelFactory.create_historical_demand_from_df(df_row)
        
        assert demand.sku_id == 'SKU_001'
        assert demand.warehouse_id == 'Whse_A'
        assert demand.actual_demand == 150
        assert demand.product_category == 'Category_001'
    
    def test_create_sku_forecast(self):
        """Test creating SKUForecast through factory"""
        forecast = DataModelFactory.create_sku_forecast(
            sku_id="SKU_001",
            warehouse_id="Whse_A",
            forecast_date=datetime.now(),
            predicted_demand=100.0,
            confidence_score=0.85,
            model_version="v1.0"
        )
        
        assert isinstance(forecast, SKUForecast)
        assert forecast.sku_id == "SKU_001"
        assert forecast.forecast_type == ForecastType.SHORT_TERM
    
    def test_create_stock_alert(self):
        """Test creating StockAlert through factory"""
        alert = DataModelFactory.create_stock_alert(
            sku_id="SKU_001",
            warehouse_id="Whse_A",
            alert_type="stockout",
            predicted_demand=100.0,
            confidence_score=0.9,
            recommended_action="Reorder immediately"
        )
        
        assert isinstance(alert, StockAlert)
        assert alert.alert_level == AlertLevel.CRITICAL  # High confidence stockout


class TestDataModelValidator:
    """Test cases for DataModelValidator"""
    
    def test_validate_forecast_batch(self):
        """Test validating a batch of forecasts"""
        forecasts = [
            SKUForecast(
                sku_id="SKU_001",
                warehouse_id="Whse_A",
                forecast_date=datetime.now(),
                predicted_demand=100.0,
                confidence_score=0.85,
                model_version="v1.0",
                forecast_type=ForecastType.SHORT_TERM
            ),
            SKUForecast(
                sku_id="SKU_002",
                warehouse_id="Whse_A",
                forecast_date=datetime.now(),
                predicted_demand=50.0,
                confidence_score=0.6,  # Low confidence
                model_version="v1.0",
                forecast_type=ForecastType.SHORT_TERM
            )
        ]
        
        results = DataModelValidator.validate_forecast_batch(forecasts)
        
        assert results['total_forecasts'] == 2
        assert results['valid_forecasts'] == 2
        assert results['high_confidence_forecasts'] == 1
        assert results['invalid_forecasts'] == 0
    
    def test_validate_historical_data_batch(self):
        """Test validating a batch of historical demand records"""
        historical_data = [
            HistoricalDemand(
                sku_id="SKU_001",
                warehouse_id="Whse_A",
                date=datetime(2023, 1, 1),
                actual_demand=150,
                product_category="Category_001"
            ),
            HistoricalDemand(
                sku_id="SKU_002",
                warehouse_id="Whse_A",
                date=datetime(2023, 1, 2),
                actual_demand=200,
                product_category="Category_002"
            )
        ]
        
        results = DataModelValidator.validate_historical_data_batch(historical_data)
        
        assert results['total_records'] == 2
        assert results['valid_records'] == 2
        assert results['invalid_records'] == 0
        assert results['date_range'] is not None