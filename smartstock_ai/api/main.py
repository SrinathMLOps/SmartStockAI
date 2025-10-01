"""
FastAPI service for SmartStockAI forecasting
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging
import os

from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster
from smartstock_ai.models.lstm_forecaster import LSTMForecaster
from smartstock_ai.models.anomaly_detector import AnomalyDetector
from smartstock_ai.data.loader import DataLoader
from smartstock_ai.data.models import SKUForecast, StockAlert
from config.config import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="SmartStockAI API",
    description="AI-powered demand forecasting and inventory optimization",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model instances
gb_forecaster = None
lstm_forecaster = None
anomaly_detector = None
data_loader = DataLoader()

# Pydantic models for API
class ForecastRequest(BaseModel):
    sku_id: str
    warehouse_id: str
    forecast_days: int = 7
    model_type: str = "gradient_boosting"  # or "lstm"

class BatchForecastRequest(BaseModel):
    requests: List[ForecastRequest]

class AlertRequest(BaseModel):
    sku_id: Optional[str] = None
    warehouse_id: Optional[str] = None
    alert_types: Optional[List[str]] = None

class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    models_loaded: Dict[str, bool]
    version: str

@app.on_event("startup")
async def startup_event():
    """Initialize models on startup"""
    global gb_forecaster, lstm_forecaster, anomaly_detector
    
    logger.info("Starting SmartStockAI API...")
    
    # Try to load pre-trained models
    try:
        gb_forecaster = GradientBoostingForecaster()
        model_files = ["models/sklearn_short_term_model.joblib", "models/gb_model_final.joblib"]
        for model_file in model_files:
            if os.path.exists(model_file):
                gb_forecaster.load_model(model_file)
                logger.info(f"Loaded Gradient Boosting model from {model_file}")
                break
    except Exception as e:
        logger.warning(f"Could not load GB model: {e}")
    
    try:
        lstm_forecaster = LSTMForecaster()
        model_files = ["models/lstm_seasonal_model.pkl", "models/lstm_model_final.pkl"]
        for model_file in model_files:
            if os.path.exists(model_file):
                lstm_forecaster.load_model(model_file)
                logger.info(f"Loaded LSTM model from {model_file}")
                break
        else:
            # If no LSTM model found, mark as not trained
            lstm_forecaster = None
    except Exception as e:
        logger.warning(f"Could not load LSTM model: {e}")
        lstm_forecaster = None
    
    try:
        anomaly_detector = AnomalyDetector()
        model_files = ["models/anomaly_detector.pkl", "models/anomaly_model_final.pkl", "models/anomaly_detector_final.pkl"]
        for model_file in model_files:
            if os.path.exists(model_file):
                anomaly_detector.load_model(model_file)
                logger.info(f"Loaded Anomaly Detector from {model_file}")
                break
        else:
            # If no anomaly model found, mark as not trained
            anomaly_detector = None
    except Exception as e:
        logger.warning(f"Could not load anomaly detector: {e}")
        anomaly_detector = None

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint with health check"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        models_loaded={
            "gradient_boosting": gb_forecaster is not None and gb_forecaster.is_trained,
            "lstm": lstm_forecaster is not None and lstm_forecaster.is_trained,
            "anomaly_detector": anomaly_detector is not None and anomaly_detector.is_trained
        },
        version="1.0.0"
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/api/v1/forecast/sku/{sku_id}")
async def forecast_sku(sku_id: str, request: ForecastRequest):
    """Generate forecast for specific SKU"""
    try:
        # Load recent data for the SKU
        data = data_loader.load_data()
        sku_data = data[
            (data['Product_Code'] == sku_id) & 
            (data['Warehouse'] == request.warehouse_id)
        ].tail(100)  # Last 100 records
        
        if len(sku_data) == 0:
            raise HTTPException(status_code=404, detail="SKU not found")
        
        # Choose model and generate forecast
        if request.model_type == "gradient_boosting" and gb_forecaster and gb_forecaster.is_trained:
            forecasts = gb_forecaster.predict(sku_data)
        elif request.model_type == "lstm" and lstm_forecaster and lstm_forecaster.is_trained:
            forecasts = lstm_forecaster.predict(sku_data, request.forecast_days)
        else:
            raise HTTPException(status_code=400, detail="Model not available")
        
        # Return forecasts for requested days
        result_forecasts = forecasts[:request.forecast_days]
        
        return {
            "sku_id": sku_id,
            "warehouse_id": request.warehouse_id,
            "forecast_days": len(result_forecasts),
            "model_type": request.model_type,
            "forecasts": [f.to_dict() for f in result_forecasts],
            "generated_at": datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Error generating forecast: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/forecast/warehouse/{warehouse_id}")
async def forecast_warehouse(warehouse_id: str, days: int = 7, limit: int = 50):
    """Generate forecasts for all SKUs in a warehouse"""
    try:
        data = data_loader.load_data()
        warehouse_data = data[data['Warehouse'] == warehouse_id]
        
        if len(warehouse_data) == 0:
            raise HTTPException(status_code=404, detail="Warehouse not found")
        
        # Get top SKUs by volume
        top_skus = warehouse_data.groupby('Product_Code')['Order_Demand'].sum().nlargest(limit).index
        
        all_forecasts = []
        
        for sku in top_skus:
            sku_data = warehouse_data[warehouse_data['Product_Code'] == sku].tail(50)
            
            if len(sku_data) > 10 and gb_forecaster and gb_forecaster.is_trained:
                try:
                    forecasts = gb_forecaster.predict(sku_data)
                    all_forecasts.extend([f.to_dict() for f in forecasts[:days]])
                except Exception as e:
                    logger.warning(f"Could not forecast {sku}: {e}")
        
        return {
            "warehouse_id": warehouse_id,
            "forecast_days": days,
            "total_skus": len(top_skus),
            "successful_forecasts": len(all_forecasts),
            "forecasts": all_forecasts,
            "generated_at": datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Error generating warehouse forecasts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/forecast/batch")
async def batch_forecast(request: BatchForecastRequest):
    """Generate batch forecasts"""
    results = []
    errors = []
    
    for forecast_req in request.requests:
        try:
            # Reuse single SKU forecast logic
            result = await forecast_sku(forecast_req.sku_id, forecast_req)
            results.append(result)
        except Exception as e:
            errors.append({
                "sku_id": forecast_req.sku_id,
                "warehouse_id": forecast_req.warehouse_id,
                "error": str(e)
            })
    
    return {
        "total_requests": len(request.requests),
        "successful": len(results),
        "failed": len(errors),
        "results": results,
        "errors": errors,
        "generated_at": datetime.now()
    }

@app.get("/api/v1/alerts")
async def get_alerts(warehouse_id: Optional[str] = None, alert_type: Optional[str] = None, limit: int = 100):
    """Get stock alerts"""
    try:
        if not anomaly_detector or not anomaly_detector.is_trained:
            raise HTTPException(status_code=503, detail="Anomaly detector not available")
        
        # Load recent data
        data = data_loader.load_data()
        recent_data = data.tail(10000)  # Last 10k records
        
        if warehouse_id:
            recent_data = recent_data[recent_data['Warehouse'] == warehouse_id]
        
        # Generate alerts
        alerts = anomaly_detector.generate_stock_alerts(recent_data)
        
        # Filter by alert type if specified
        if alert_type:
            alerts = [a for a in alerts if a.alert_type == alert_type]
        
        # Sort by urgency and limit
        alerts.sort(key=lambda x: (x.is_urgent(), x.confidence_score), reverse=True)
        alerts = alerts[:limit]
        
        return {
            "total_alerts": len(alerts),
            "urgent_alerts": sum(1 for a in alerts if a.is_urgent()),
            "alerts": [a.to_dict() for a in alerts],
            "generated_at": datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Error generating alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/model/status")
async def model_status():
    """Get model status and metrics"""
    status = {
        "gradient_boosting": {
            "loaded": gb_forecaster is not None,
            "trained": gb_forecaster.is_trained if gb_forecaster else False,
            "metrics": gb_forecaster.model_metrics.to_dict() if gb_forecaster and gb_forecaster.model_metrics else None
        },
        "lstm": {
            "loaded": lstm_forecaster is not None,
            "trained": lstm_forecaster.is_trained if lstm_forecaster else False,
            "metrics": lstm_forecaster.model_metrics.to_dict() if lstm_forecaster and lstm_forecaster.model_metrics else None
        },
        "anomaly_detector": {
            "loaded": anomaly_detector is not None,
            "trained": anomaly_detector.is_trained if anomaly_detector else False
        }
    }
    
    return {
        "models": status,
        "api_version": "1.0.0",
        "timestamp": datetime.now()
    }

@app.post("/api/v1/retrain")
async def trigger_retrain(background_tasks: BackgroundTasks, model_type: str = "gradient_boosting"):
    """Trigger model retraining"""
    
    def retrain_model():
        try:
            logger.info(f"Starting {model_type} model retraining...")
            data = data_loader.load_data()
            
            if model_type == "gradient_boosting":
                global gb_forecaster
                gb_forecaster = GradientBoostingForecaster()
                # Add feature engineering here
                results = gb_forecaster.train(data.sample(n=min(50000, len(data))))
                gb_forecaster.save_model("models/sklearn_short_term_model.joblib")
                
            elif model_type == "lstm":
                global lstm_forecaster
                lstm_forecaster = LSTMForecaster()
                # Focus on one product for LSTM
                top_product = data['Product_Code'].value_counts().index[0]
                product_data = data[data['Product_Code'] == top_product]
                results = lstm_forecaster.train(product_data)
                lstm_forecaster.save_model("models/lstm_seasonal_model.pkl")
                
            logger.info(f"{model_type} retraining completed successfully")
            
        except Exception as e:
            logger.error(f"Retraining failed: {e}")
    
    background_tasks.add_task(retrain_model)
    
    return {
        "message": f"{model_type} retraining started",
        "status": "accepted",
        "timestamp": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)