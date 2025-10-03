"""
Data models for SmartStockAI MLOps system.
Implements SKU forecasts, historical demand, and model metrics tracking.
"""
from datetime import datetime
from typing import Optional, Dict
from pydantic import BaseModel, Field, validator


class SKUForecast(BaseModel):
    """SKU-level demand forecast with confidence scoring."""
    sku_id: str = Field(..., description="Unique SKU identifier")
    warehouse_id: str = Field(..., description="Warehouse location identifier")
    forecast_date: datetime = Field(..., description="Date for which demand is forecasted")
    predicted_demand: float = Field(..., ge=0, description="Predicted demand quantity")
    confidence_score: float = Field(..., ge=0, le=1, description="Prediction confidence (0-1)")
    model_version: str = Field(..., description="Model version used for prediction")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp of forecast creation")
    
    @validator('confidence_score')
    def validate_confidence(cls, v):
        """Ensure confidence score is between 0 and 1."""
        if not 0 <= v <= 1:
            raise ValueError('Confidence score must be between 0 and 1')
        return v
    
    @validator('predicted_demand')
    def validate_demand(cls, v):
        """Ensure predicted demand is non-negative."""
        if v < 0:
            raise ValueError('Predicted demand cannot be negative')
        return v
    
    def is_low_confidence(self) -> bool:
        """Check if forecast has low confidence (below 70% threshold)."""
        return self.confidence_score < 0.7


class HistoricalDemand(BaseModel):
    """Historical demand data for SKU at specific warehouse."""
    sku_id: str = Field(..., description="Unique SKU identifier")
    warehouse_id: str = Field(..., description="Warehouse location identifier")
    date: datetime = Field(..., description="Date of actual demand")
    actual_demand: int = Field(..., ge=0, description="Actual demand quantity")
    shipment_count: int = Field(..., ge=0, description="Number of shipments")
    seasonal_factors: Optional[Dict[str, float]] = Field(default=None, description="Seasonal adjustment factors")
    
    @validator('actual_demand', 'shipment_count')
    def validate_non_negative(cls, v):
        """Ensure counts are non-negative."""
        if v < 0:
            raise ValueError('Demand and shipment counts must be non-negative')
        return v


class ModelMetrics(BaseModel):
    """Performance and cost metrics for ML models."""
    model_id: str = Field(..., description="Unique model identifier")
    accuracy_score: float = Field(..., ge=0, le=1, description="Overall accuracy score")
    mae: float = Field(..., ge=0, description="Mean Absolute Error")
    mape: float = Field(..., ge=0, description="Mean Absolute Percentage Error")
    training_cost: float = Field(..., ge=0, description="Cost of training in GBP")
    inference_cost: float = Field(..., ge=0, description="Cost of inference in GBP")
    last_updated: datetime = Field(default_factory=datetime.utcnow, description="Last metrics update timestamp")
    
    @validator('accuracy_score')
    def validate_accuracy(cls, v):
        """Ensure accuracy is between 0 and 1."""
        if not 0 <= v <= 1:
            raise ValueError('Accuracy score must be between 0 and 1')
        return v
    
    def needs_retraining(self) -> bool:
        """Check if model accuracy is below 80% threshold."""
        return self.accuracy_score < 0.8
    
    def calculate_roi(self, cost_savings: float) -> float:
        """Calculate ROI: (Cost Savings) / (Training + Inference Costs)."""
        total_cost = self.training_cost + self.inference_cost
        if total_cost == 0:
            return 0.0
        return cost_savings / total_cost


class StockAlert(BaseModel):
    """Stock alert for replenishment system."""
    sku_id: str = Field(..., description="SKU identifier")
    warehouse_id: str = Field(..., description="Warehouse identifier")
    alert_type: str = Field(..., description="Alert type (stockout_risk, surge_demand)")
    alert_level: str = Field(..., description="Alert level (CRITICAL, HIGH, MEDIUM, LOW)")
    current_stock: Optional[float] = Field(None, description="Current stock level")
    predicted_demand: float = Field(..., description="Predicted demand")
    recommended_action: str = Field(..., description="Recommended action")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence score")
    cost_impact: float = Field(..., ge=0, description="Estimated cost impact in GBP")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Alert timestamp")
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'sku_id': self.sku_id,
            'warehouse_id': self.warehouse_id,
            'alert_type': self.alert_type,
            'alert_level': self.alert_level,
            'current_stock': self.current_stock,
            'predicted_demand': self.predicted_demand,
            'recommended_action': self.recommended_action,
            'confidence_score': self.confidence_score,
            'cost_impact': self.cost_impact,
            'created_at': self.created_at.isoformat()
        }


class AlertLevel:
    """Alert level constants."""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"



class ForecastType:
    """Forecast type constants."""
    SHORT_TERM = "short_term"  # 1-7 days
    LONG_TERM = "long_term"    # 30-365 days
    SEASONAL = "seasonal"


class DataModelFactory:
    """Factory for creating data model instances."""
    
    @staticmethod
    def create_forecast(sku_id: str, warehouse_id: str, forecast_date: datetime,
                       predicted_demand: float, confidence_score: float,
                       model_version: str) -> SKUForecast:
        """Create SKUForecast instance."""
        return SKUForecast(
            sku_id=sku_id,
            warehouse_id=warehouse_id,
            forecast_date=forecast_date,
            predicted_demand=predicted_demand,
            confidence_score=confidence_score,
            model_version=model_version
        )
    
    @staticmethod
    def create_alert(sku_id: str, warehouse_id: str, alert_type: str,
                    alert_level: str, predicted_demand: float,
                    recommended_action: str, confidence_score: float,
                    cost_impact: float, current_stock: Optional[float] = None) -> StockAlert:
        """Create StockAlert instance."""
        return StockAlert(
            sku_id=sku_id,
            warehouse_id=warehouse_id,
            alert_type=alert_type,
            alert_level=alert_level,
            current_stock=current_stock,
            predicted_demand=predicted_demand,
            recommended_action=recommended_action,
            confidence_score=confidence_score,
            cost_impact=cost_impact
        )
