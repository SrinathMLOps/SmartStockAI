"""
Unit tests for data models.
"""
import pytest
from datetime import datetime
from pydantic import ValidationError
from smartstock_ai.data.models import SKUForecast, HistoricalDemand, ModelMetrics


class TestSKUForecast:
    """Test SKUForecast model validation and methods."""
    
    def test_valid_forecast(self):
        """Test creating a valid SKU forecast."""
        forecast = SKUForecast(
            sku_id="SKU001",
            warehouse_id="WH001",
            forecast_date=datetime(2025, 10, 3),
            predicted_demand=100.5,
            confidence_score=0.85,
            model_version="v1.0"
        )
        assert forecast.sku_id == "SKU001"
        assert forecast.predicted_demand == 100.5
        assert forecast.confidence_score == 0.85
    
    def test_negative_demand_raises_error(self):
        """Test that negative demand raises validation error."""
        with pytest.raises(ValidationError):
            SKUForecast(
                sku_id="SKU001",
                warehouse_id="WH001",
                forecast_date=datetime(2025, 10, 3),
                predicted_demand=-10,
                confidence_score=0.85,
                model_version="v1.0"
            )
    
    def test_invalid_confidence_score(self):
        """Test that confidence score outside 0-1 raises error."""
        with pytest.raises(ValidationError):
            SKUForecast(
                sku_id="SKU001",
                warehouse_id="WH001",
                forecast_date=datetime(2025, 10, 3),
                predicted_demand=100,
                confidence_score=1.5,
                model_version="v1.0"
            )
    
    def test_low_confidence_detection(self):
        """Test low confidence flag (below 70%)."""
        low_conf = SKUForecast(
            sku_id="SKU001",
            warehouse_id="WH001",
            forecast_date=datetime(2025, 10, 3),
            predicted_demand=100,
            confidence_score=0.65,
            model_version="v1.0"
        )
        assert low_conf.is_low_confidence() is True
        
        high_conf = SKUForecast(
            sku_id="SKU001",
            warehouse_id="WH001",
            forecast_date=datetime(2025, 10, 3),
            predicted_demand=100,
            confidence_score=0.85,
            model_version="v1.0"
        )
        assert high_conf.is_low_confidence() is False


class TestHistoricalDemand:
    """Test HistoricalDemand model validation."""
    
    def test_valid_historical_demand(self):
        """Test creating valid historical demand record."""
        demand = HistoricalDemand(
            sku_id="SKU001",
            warehouse_id="WH001",
            date=datetime(2025, 10, 1),
            actual_demand=150,
            shipment_count=5,
            seasonal_factors={"winter": 1.2}
        )
        assert demand.actual_demand == 150
        assert demand.shipment_count == 5
    
    def test_negative_demand_raises_error(self):
        """Test that negative actual demand raises error."""
        with pytest.raises(ValidationError):
            HistoricalDemand(
                sku_id="SKU001",
                warehouse_id="WH001",
                date=datetime(2025, 10, 1),
                actual_demand=-5,
                shipment_count=5
            )
    
    def test_optional_seasonal_factors(self):
        """Test that seasonal factors are optional."""
        demand = HistoricalDemand(
            sku_id="SKU001",
            warehouse_id="WH001",
            date=datetime(2025, 10, 1),
            actual_demand=150,
            shipment_count=5
        )
        assert demand.seasonal_factors is None


class TestModelMetrics:
    """Test ModelMetrics model validation and methods."""
    
    def test_valid_metrics(self):
        """Test creating valid model metrics."""
        metrics = ModelMetrics(
            model_id="model_v1",
            accuracy_score=0.87,
            mae=5.2,
            mape=3.1,
            training_cost=25.50,
            inference_cost=2.30
        )
        assert metrics.accuracy_score == 0.87
        assert metrics.mae == 5.2
    
    def test_needs_retraining_threshold(self):
        """Test retraining trigger at 80% accuracy threshold."""
        low_accuracy = ModelMetrics(
            model_id="model_v1",
            accuracy_score=0.75,
            mae=5.2,
            mape=3.1,
            training_cost=25.50,
            inference_cost=2.30
        )
        assert low_accuracy.needs_retraining() is True
        
        high_accuracy = ModelMetrics(
            model_id="model_v1",
            accuracy_score=0.85,
            mae=5.2,
            mape=3.1,
            training_cost=25.50,
            inference_cost=2.30
        )
        assert high_accuracy.needs_retraining() is False
    
    def test_roi_calculation(self):
        """Test ROI calculation formula."""
        metrics = ModelMetrics(
            model_id="model_v1",
            accuracy_score=0.87,
            mae=5.2,
            mape=3.1,
            training_cost=100.0,
            inference_cost=50.0
        )
        roi = metrics.calculate_roi(cost_savings=300.0)
        assert roi == 2.0  # 300 / (100 + 50) = 2.0
    
    def test_roi_with_zero_cost(self):
        """Test ROI calculation when costs are zero."""
        metrics = ModelMetrics(
            model_id="model_v1",
            accuracy_score=0.87,
            mae=5.2,
            mape=3.1,
            training_cost=0.0,
            inference_cost=0.0
        )
        roi = metrics.calculate_roi(cost_savings=300.0)
        assert roi == 0.0
