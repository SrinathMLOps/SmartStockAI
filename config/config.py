"""
Configuration settings for SmartStockAI
"""
import os
from typing import Dict, Any


class Settings:
    """Application settings"""
    
    def __init__(self):
        # Environment
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.debug = os.getenv("DEBUG", "true").lower() == "true"
        
        # Data paths
        self.dataset_path = os.getenv("DATASET_PATH", "dataset/archive (1)/Historical Product Demand.csv")
        self.model_output_path = os.getenv("MODEL_OUTPUT_PATH", "models/trained")
        
        # Model parameters
        self.forecast_accuracy_threshold = float(os.getenv("FORECAST_ACCURACY_THRESHOLD", "0.80"))
        self.confidence_threshold = float(os.getenv("CONFIDENCE_THRESHOLD", "0.70"))
        self.retraining_uplift_threshold = float(os.getenv("RETRAINING_UPLIFT_THRESHOLD", "0.03"))
        
        # API settings
        self.api_host = os.getenv("API_HOST", "0.0.0.0")
        self.api_port = int(os.getenv("API_PORT", "8000"))
        
        # Scaling settings
        self.forecast_window_start = int(os.getenv("FORECAST_WINDOW_START", "5"))  # 5 AM
        self.forecast_window_end = int(os.getenv("FORECAST_WINDOW_END", "10"))   # 10 AM
        self.max_nodes_per_region = int(os.getenv("MAX_NODES_PER_REGION", "3"))
        self.scale_down_idle_minutes = int(os.getenv("SCALE_DOWN_IDLE_MINUTES", "30"))
        
        # Cost thresholds
        self.budget_alert_threshold = float(os.getenv("BUDGET_ALERT_THRESHOLD", "0.80"))
        self.emergency_scale_threshold = float(os.getenv("EMERGENCY_SCALE_THRESHOLD", "1.20"))


# Global settings instance
settings = Settings()