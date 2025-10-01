"""
Data models for SmartStockAI
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np
from enum import Enum


class ForecastType(Enum):
    """Types of forecasts"""
    SHORT_TERM = "short_term"  # 1-7 days
    SEASONAL = "seasonal"      # 30-365 days
    ANOMALY = "anomaly"        # Outlier detection


class AlertLevel(Enum):
    """Alert severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SKUForecast:
    """SKU-level demand forecast model"""
    sku_id: str
    warehouse_id: str
    forecast_date: datetime
    predicted_demand: float
    confidence_score: float
    model_version: str
    forecast_type: ForecastType
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate forecast data after initialization"""
        self._validate()
    
    def _validate(self):
        """Validate forecast parameters"""
        if not self.sku_id or not isinstance(self.sku_id, str):
            raise ValueError("SKU ID must be a non-empty string")
        
        if not self.warehouse_id or not isinstance(self.warehouse_id, str):
            raise ValueError("Warehouse ID must be a non-empty string")
        
        if self.predicted_demand < 0:
            raise ValueError("Predicted demand cannot be negative")
        
        if not 0 <= self.confidence_score <= 1:
            raise ValueError("Confidence score must be between 0 and 1")
        
        if not isinstance(self.forecast_date, datetime):
            raise ValueError("Forecast date must be a datetime object")
    
    def is_high_confidence(self, threshold: float = 0.70) -> bool:
        """Check if forecast has high confidence"""
        return self.confidence_score >= threshold
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API responses"""
        return {
            'sku_id': self.sku_id,
            'warehouse_id': self.warehouse_id,
            'forecast_date': self.forecast_date.isoformat(),
            'predicted_demand': self.predicted_demand,
            'confidence_score': self.confidence_score,
            'model_version': self.model_version,
            'forecast_type': self.forecast_type.value,
            'created_at': self.created_at.isoformat()
        }


@dataclass
class HistoricalDemand:
    """Historical demand data model"""
    sku_id: str
    warehouse_id: str
    date: datetime
    actual_demand: int
    product_category: str
    seasonal_factors: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate historical demand data"""
        self._validate()
    
    def _validate(self):
        """Validate historical demand parameters"""
        if not self.sku_id or not isinstance(self.sku_id, str):
            raise ValueError("SKU ID must be a non-empty string")
        
        if not self.warehouse_id or not isinstance(self.warehouse_id, str):
            raise ValueError("Warehouse ID must be a non-empty string")
        
        if self.actual_demand < 0:
            raise ValueError("Actual demand cannot be negative")
        
        if not isinstance(self.date, datetime):
            raise ValueError("Date must be a datetime object")
    
    def add_seasonal_factor(self, factor_name: str, value: float):
        """Add seasonal factor to the record"""
        self.seasonal_factors[factor_name] = value
    
    def get_day_of_week(self) -> int:
        """Get day of week (0=Monday, 6=Sunday)"""
        return self.date.weekday()
    
    def get_month(self) -> int:
        """Get month number"""
        return self.date.month
    
    def get_quarter(self) -> int:
        """Get quarter number"""
        return (self.date.month - 1) // 3 + 1
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'sku_id': self.sku_id,
            'warehouse_id': self.warehouse_id,
            'date': self.date.isoformat(),
            'actual_demand': self.actual_demand,
            'product_category': self.product_category,
            'seasonal_factors': self.seasonal_factors,
            'day_of_week': self.get_day_of_week(),
            'month': self.get_month(),
            'quarter': self.get_quarter()
        }


@dataclass
class ModelMetrics:
    """Model performance metrics"""
    model_id: str
    model_type: ForecastType
    accuracy_score: float
    mae: float  # Mean Absolute Error
    mape: float  # Mean Absolute Percentage Error
    rmse: float  # Root Mean Square Error
    training_cost: float
    inference_cost: float
    training_duration_minutes: float
    last_updated: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate model metrics"""
        self._validate()
    
    def _validate(self):
        """Validate model metrics"""
        if not self.model_id or not isinstance(self.model_id, str):
            raise ValueError("Model ID must be a non-empty string")
        
        if not 0 <= self.accuracy_score <= 1:
            raise ValueError("Accuracy score must be between 0 and 1")
        
        if self.mae < 0 or self.mape < 0 or self.rmse < 0:
            raise ValueError("Error metrics cannot be negative")
        
        if self.training_cost < 0 or self.inference_cost < 0:
            raise ValueError("Costs cannot be negative")
    
    def calculate_roi(self, cost_savings: float) -> float:
        """Calculate ROI based on cost savings"""
        total_cost = self.training_cost + self.inference_cost
        if total_cost == 0:
            return 0.0
        return (cost_savings - total_cost) / total_cost
    
    def is_performance_acceptable(self, threshold: float = 0.80) -> bool:
        """Check if model performance meets threshold"""
        return self.accuracy_score >= threshold
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'model_id': self.model_id,
            'model_type': self.model_type.value,
            'accuracy_score': self.accuracy_score,
            'mae': self.mae,
            'mape': self.mape,
            'rmse': self.rmse,
            'training_cost': self.training_cost,
            'inference_cost': self.inference_cost,
            'training_duration_minutes': self.training_duration_minutes,
            'last_updated': self.last_updated.isoformat()
        }


@dataclass
class StockAlert:
    """Stock level alert model"""
    sku_id: str
    warehouse_id: str
    alert_type: str  # 'stockout', 'surge', 'replenishment'
    alert_level: AlertLevel
    current_stock: Optional[float]
    predicted_demand: float
    recommended_action: str
    confidence_score: float
    cost_impact: Optional[float]
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate alert data"""
        self._validate()
    
    def _validate(self):
        """Validate alert parameters"""
        if not self.sku_id or not isinstance(self.sku_id, str):
            raise ValueError("SKU ID must be a non-empty string")
        
        if not self.warehouse_id or not isinstance(self.warehouse_id, str):
            raise ValueError("Warehouse ID must be a non-empty string")
        
        if self.predicted_demand < 0:
            raise ValueError("Predicted demand cannot be negative")
        
        if not 0 <= self.confidence_score <= 1:
            raise ValueError("Confidence score must be between 0 and 1")
        
        if self.current_stock is not None and self.current_stock < 0:
            raise ValueError("Current stock cannot be negative")
    
    def is_urgent(self) -> bool:
        """Check if alert requires immediate attention"""
        return self.alert_level in [AlertLevel.HIGH, AlertLevel.CRITICAL]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API responses"""
        return {
            'sku_id': self.sku_id,
            'warehouse_id': self.warehouse_id,
            'alert_type': self.alert_type,
            'alert_level': self.alert_level.value,
            'current_stock': self.current_stock,
            'predicted_demand': self.predicted_demand,
            'recommended_action': self.recommended_action,
            'confidence_score': self.confidence_score,
            'cost_impact': self.cost_impact,
            'created_at': self.created_at.isoformat(),
            'is_urgent': self.is_urgent()
        }


@dataclass
class WarehouseMetrics:
    """Warehouse-level performance metrics"""
    warehouse_id: str
    total_skus: int
    active_skus: int
    avg_forecast_accuracy: float
    total_demand_volume: float
    stockout_incidents: int
    overstock_incidents: int
    cost_savings: float
    last_updated: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate warehouse metrics"""
        self._validate()
    
    def _validate(self):
        """Validate warehouse metrics"""
        if not self.warehouse_id or not isinstance(self.warehouse_id, str):
            raise ValueError("Warehouse ID must be a non-empty string")
        
        if self.total_skus < 0 or self.active_skus < 0:
            raise ValueError("SKU counts cannot be negative")
        
        if self.active_skus > self.total_skus:
            raise ValueError("Active SKUs cannot exceed total SKUs")
        
        if not 0 <= self.avg_forecast_accuracy <= 1:
            raise ValueError("Average forecast accuracy must be between 0 and 1")
    
    def get_sku_utilization_rate(self) -> float:
        """Calculate SKU utilization rate"""
        if self.total_skus == 0:
            return 0.0
        return self.active_skus / self.total_skus
    
    def get_incident_rate(self) -> float:
        """Calculate total incident rate per active SKU"""
        if self.active_skus == 0:
            return 0.0
        return (self.stockout_incidents + self.overstock_incidents) / self.active_skus
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'warehouse_id': self.warehouse_id,
            'total_skus': self.total_skus,
            'active_skus': self.active_skus,
            'avg_forecast_accuracy': self.avg_forecast_accuracy,
            'total_demand_volume': self.total_demand_volume,
            'stockout_incidents': self.stockout_incidents,
            'overstock_incidents': self.overstock_incidents,
            'cost_savings': self.cost_savings,
            'sku_utilization_rate': self.get_sku_utilization_rate(),
            'incident_rate': self.get_incident_rate(),
            'last_updated': self.last_updated.isoformat()
        }


class DataModelFactory:
    """Factory class for creating data models from various sources"""
    
    @staticmethod
    def create_historical_demand_from_df(df_row: pd.Series) -> HistoricalDemand:
        """Create HistoricalDemand from DataFrame row"""
        return HistoricalDemand(
            sku_id=str(df_row['Product_Code']),
            warehouse_id=str(df_row['Warehouse']),
            date=pd.to_datetime(df_row['Date']),
            actual_demand=int(df_row['Order_Demand']),
            product_category=str(df_row['Product_Category'])
        )
    
    @staticmethod
    def create_sku_forecast(
        sku_id: str,
        warehouse_id: str,
        forecast_date: datetime,
        predicted_demand: float,
        confidence_score: float,
        model_version: str,
        forecast_type: ForecastType = ForecastType.SHORT_TERM
    ) -> SKUForecast:
        """Create SKUForecast with validation"""
        return SKUForecast(
            sku_id=sku_id,
            warehouse_id=warehouse_id,
            forecast_date=forecast_date,
            predicted_demand=predicted_demand,
            confidence_score=confidence_score,
            model_version=model_version,
            forecast_type=forecast_type
        )
    
    @staticmethod
    def create_stock_alert(
        sku_id: str,
        warehouse_id: str,
        alert_type: str,
        predicted_demand: float,
        confidence_score: float,
        recommended_action: str,
        current_stock: Optional[float] = None,
        cost_impact: Optional[float] = None
    ) -> StockAlert:
        """Create StockAlert with appropriate alert level"""
        
        # Determine alert level based on type and confidence
        if alert_type == "stockout" and confidence_score > 0.8:
            alert_level = AlertLevel.CRITICAL
        elif alert_type == "surge" and confidence_score > 0.7:
            alert_level = AlertLevel.HIGH
        elif confidence_score > 0.6:
            alert_level = AlertLevel.MEDIUM
        else:
            alert_level = AlertLevel.LOW
        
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


class DataModelValidator:
    """Validation utilities for data models"""
    
    @staticmethod
    def validate_forecast_batch(forecasts: List[SKUForecast]) -> Dict[str, Any]:
        """Validate a batch of forecasts"""
        validation_results = {
            'total_forecasts': len(forecasts),
            'valid_forecasts': 0,
            'invalid_forecasts': 0,
            'high_confidence_forecasts': 0,
            'errors': []
        }
        
        for i, forecast in enumerate(forecasts):
            try:
                forecast._validate()
                validation_results['valid_forecasts'] += 1
                
                if forecast.is_high_confidence():
                    validation_results['high_confidence_forecasts'] += 1
                    
            except ValueError as e:
                validation_results['invalid_forecasts'] += 1
                validation_results['errors'].append(f"Forecast {i}: {str(e)}")
        
        return validation_results
    
    @staticmethod
    def validate_historical_data_batch(historical_data: List[HistoricalDemand]) -> Dict[str, Any]:
        """Validate a batch of historical demand records"""
        validation_results = {
            'total_records': len(historical_data),
            'valid_records': 0,
            'invalid_records': 0,
            'date_range': None,
            'errors': []
        }
        
        valid_dates = []
        
        for i, record in enumerate(historical_data):
            try:
                record._validate()
                validation_results['valid_records'] += 1
                valid_dates.append(record.date)
                
            except ValueError as e:
                validation_results['invalid_records'] += 1
                validation_results['errors'].append(f"Record {i}: {str(e)}")
        
        if valid_dates:
            validation_results['date_range'] = {
                'start': min(valid_dates).isoformat(),
                'end': max(valid_dates).isoformat()
            }
        
        return validation_results