"""
Automated retraining pipeline with ROI-based decisions.
"""
from typing import Dict, Optional, Tuple
from datetime import datetime
import logging
from smartstock_ai.data.models import ModelMetrics
from smartstock_ai.monitoring.performance_monitor import PerformanceMonitor

logger = logging.getLogger(__name__)


class RetrainingPipeline:
    """Automated model retraining with ROI checks."""
    
    def __init__(self, accuracy_threshold: float = 0.8, uplift_threshold: float = 0.03):
        """Initialize retraining pipeline."""
        self.accuracy_threshold = accuracy_threshold
        self.uplift_threshold = uplift_threshold
        self.monitor = PerformanceMonitor(accuracy_threshold)
    
    def should_retrain(self, current_metrics: ModelMetrics, 
                      expected_uplift: float) -> Tuple[bool, str]:
        """Determine if retraining should proceed."""
        if current_metrics.accuracy_score < self.accuracy_threshold:
            if expected_uplift >= self.uplift_threshold:
                return True, f"Accuracy {current_metrics.accuracy_score:.2%} below threshold, uplift {expected_uplift:.2%} sufficient"
            else:
                return False, f"Uplift {expected_uplift:.2%} below {self.uplift_threshold:.2%} threshold"
        return False, "Accuracy above threshold"
    
    def calculate_roi(self, training_cost: float, expected_savings: float) -> float:
        """Calculate expected ROI from retraining."""
        if training_cost == 0:
            return 0.0
        return expected_savings / training_cost
    
    def trigger_retraining(self, model_id: str, reason: str) -> Dict:
        """Trigger model retraining."""
        logger.info(f"Triggering retraining for {model_id}: {reason}")
        return {
            'model_id': model_id,
            'triggered_at': datetime.utcnow(),
            'reason': reason,
            'status': 'initiated'
        }
