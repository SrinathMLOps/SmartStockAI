"""
Model performance monitoring and drift detection
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import logging
from scipy import stats
import json

from smartstock_ai.data.models import ModelMetrics
from config.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelPerformanceMonitor:
    """Monitor model performance and detect drift"""
    
    def __init__(self, model_id: str):
        self.model_id = model_id
        self.performance_history = []
        self.drift_alerts = []
        self.baseline_metrics = None
        
    def log_prediction_batch(self, predictions: np.ndarray, actuals: np.ndarray, 
                           features: Optional[np.ndarray] = None, timestamp: Optional[datetime] = None) -> Dict[str, float]:
        """Log a batch of predictions for monitoring"""
        
        if timestamp is None:
            timestamp = datetime.now()
            
        # Calculate metrics
        mae = np.mean(np.abs(predictions - actuals))
        mse = np.mean((predictions - actuals) ** 2)
        rmse = np.sqrt(mse)
        mape = np.mean(np.abs((actuals - predictions) / np.maximum(actuals, 1)))
        
        # R² score
        ss_res = np.sum((actuals - predictions) ** 2)
        ss_tot = np.sum((actuals - np.mean(actuals)) ** 2)
        r2_score = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
        
        metrics = {
            'timestamp': timestamp,
            'mae': mae,
            'mse': mse,
            'rmse': rmse,
            'mape': mape,
            'r2_score': max(0, r2_score),
            'sample_count': len(predictions),
            'mean_prediction': np.mean(predictions),
            'mean_actual': np.mean(actuals)
        }
        
        # Feature drift detection if features provided
        if features is not None:
            drift_score = self._calculate_feature_drift(features)
            metrics['feature_drift_score'] = drift_score
        
        self.performance_history.append(metrics)
        
        # Check for performance degradation
        self._check_performance_alerts(metrics)
        
        logger.info(f"Logged performance: MAE={mae:.2f}, R²={r2_score:.3f}")
        
        return metrics
    
    def _calculate_feature_drift(self, current_features: np.ndarray) -> float:
        """Calculate feature drift using KS test"""
        if not hasattr(self, 'baseline_features') or self.baseline_features is None:
            self.baseline_features = current_features
            return 0.0
        
        drift_scores = []
        
        # Compare each feature using KS test
        for i in range(min(current_features.shape[1], self.baseline_features.shape[1])):
            try:
                ks_stat, p_value = stats.ks_2samp(
                    self.baseline_features[:, i], 
                    current_features[:, i]
                )
                drift_scores.append(ks_stat)
            except:
                drift_scores.append(0.0)
        
        return np.mean(drift_scores) if drift_scores else 0.0
    
    def _check_performance_alerts(self, current_metrics: Dict[str, Any]) -> None:
        """Check for performance degradation alerts"""
        
        # Set baseline if not exists
        if self.baseline_metrics is None and len(self.performance_history) >= 5:
            recent_metrics = self.performance_history[-5:]
            self.baseline_metrics = {
                'mae': np.mean([m['mae'] for m in recent_metrics]),
                'r2_score': np.mean([m['r2_score'] for m in recent_metrics]),
                'mape': np.mean([m['mape'] for m in recent_metrics])
            }
            logger.info("Baseline metrics established")
            return
        
        if self.baseline_metrics is None:
            return
        
        # Check accuracy threshold (80%)
        if current_metrics['r2_score'] < settings.forecast_accuracy_threshold:
            alert = {
                'timestamp': current_metrics['timestamp'],
                'alert_type': 'accuracy_degradation',
                'current_accuracy': current_metrics['r2_score'],
                'threshold': settings.forecast_accuracy_threshold,
                'severity': 'high'
            }
            self.drift_alerts.append(alert)
            logger.warning(f"Accuracy alert: {current_metrics['r2_score']:.3f} < {settings.forecast_accuracy_threshold}")
        
        # Check drift
        if 'feature_drift_score' in current_metrics and current_metrics['feature_drift_score'] > 0.3:
            alert = {
                'timestamp': current_metrics['timestamp'],
                'alert_type': 'feature_drift',
                'drift_score': current_metrics['feature_drift_score'],
                'threshold': 0.3,
                'severity': 'medium'
            }
            self.drift_alerts.append(alert)
            logger.warning(f"Feature drift detected: {current_metrics['feature_drift_score']:.3f}")
    
    def should_retrain(self) -> Tuple[bool, str]:
        """Determine if model should be retrained"""
        
        if len(self.performance_history) < 5:
            return False, "Insufficient performance history"
        
        recent_metrics = self.performance_history[-5:]
        current_accuracy = np.mean([m['r2_score'] for m in recent_metrics])
        
        # Check accuracy threshold
        if current_accuracy < settings.forecast_accuracy_threshold:
            return True, f"Accuracy below threshold: {current_accuracy:.3f} < {settings.forecast_accuracy_threshold}"
        
        # Check for recent drift alerts
        recent_alerts = [a for a in self.drift_alerts 
                        if a['timestamp'] > datetime.now() - timedelta(hours=24)]
        
        if len(recent_alerts) >= 3:
            return True, f"Multiple drift alerts in 24h: {len(recent_alerts)}"
        
        # Check performance trend
        if len(self.performance_history) >= 10:
            recent_trend = [m['r2_score'] for m in self.performance_history[-10:]]
            if len(recent_trend) >= 5:
                slope = np.polyfit(range(len(recent_trend)), recent_trend, 1)[0]
                if slope < -0.01:  # Declining trend
                    return True, f"Declining performance trend: {slope:.4f}"
        
        return False, "Performance stable"
    
    def get_performance_summary(self, days: int = 7) -> Dict[str, Any]:
        """Get performance summary for last N days"""
        
        cutoff_time = datetime.now() - timedelta(days=days)
        recent_metrics = [m for m in self.performance_history 
                         if m['timestamp'] > cutoff_time]
        
        if not recent_metrics:
            return {"error": "No recent performance data"}
        
        # Calculate aggregated metrics
        summary = {
            'period_days': days,
            'total_predictions': sum(m['sample_count'] for m in recent_metrics),
            'avg_mae': np.mean([m['mae'] for m in recent_metrics]),
            'avg_r2_score': np.mean([m['r2_score'] for m in recent_metrics]),
            'avg_mape': np.mean([m['mape'] for m in recent_metrics]),
            'performance_trend': self._calculate_trend(recent_metrics),
            'drift_alerts': len([a for a in self.drift_alerts if a['timestamp'] > cutoff_time]),
            'should_retrain': self.should_retrain()[0],
            'retrain_reason': self.should_retrain()[1]
        }
        
        return summary
    
    def _calculate_trend(self, metrics: List[Dict]) -> str:
        """Calculate performance trend"""
        if len(metrics) < 3:
            return "insufficient_data"
        
        r2_scores = [m['r2_score'] for m in metrics]
        slope = np.polyfit(range(len(r2_scores)), r2_scores, 1)[0]
        
        if slope > 0.005:
            return "improving"
        elif slope < -0.005:
            return "declining"
        else:
            return "stable"


class AutoRetrainer:
    """Automatic model retraining based on performance monitoring"""
    
    def __init__(self, monitor: ModelPerformanceMonitor):
        self.monitor = monitor
        self.retraining_history = []
        
    def check_retraining_schedule(self) -> Dict[str, Any]:
        """Check if retraining should be triggered"""
        
        should_retrain, reason = self.monitor.should_retrain()
        
        # Check ROI threshold (3% improvement expected)
        expected_improvement = self._estimate_improvement()
        
        if should_retrain and expected_improvement >= settings.retraining_uplift_threshold:
            return {
                'should_retrain': True,
                'reason': reason,
                'expected_improvement': expected_improvement,
                'timestamp': datetime.now()
            }
        elif should_retrain:
            return {
                'should_retrain': False,
                'reason': f"Expected improvement ({expected_improvement:.3f}) below threshold ({settings.retraining_uplift_threshold})",
                'expected_improvement': expected_improvement,
                'timestamp': datetime.now()
            }
        else:
            return {
                'should_retrain': False,
                'reason': reason,
                'expected_improvement': expected_improvement,
                'timestamp': datetime.now()
            }
    
    def _estimate_improvement(self) -> float:
        """Estimate expected accuracy improvement from retraining"""
        
        if len(self.monitor.performance_history) < 10:
            return 0.05  # Default 5% improvement estimate
        
        # Calculate performance degradation
        recent_performance = np.mean([m['r2_score'] for m in self.monitor.performance_history[-5:]])
        baseline_performance = self.monitor.baseline_metrics['r2_score'] if self.monitor.baseline_metrics else 0.8
        
        degradation = max(0, baseline_performance - recent_performance)
        
        # Estimate improvement as recovering degradation + small boost
        estimated_improvement = degradation + 0.02  # 2% additional improvement
        
        return min(estimated_improvement, 0.15)  # Cap at 15% improvement
    
    def trigger_retraining(self, model_trainer_callback) -> Dict[str, Any]:
        """Trigger model retraining"""
        
        retraining_decision = self.check_retraining_schedule()
        
        if not retraining_decision['should_retrain']:
            return retraining_decision
        
        try:
            # Call the model trainer
            start_time = datetime.now()
            training_results = model_trainer_callback()
            end_time = datetime.now()
            
            retraining_record = {
                'timestamp': start_time,
                'duration_minutes': (end_time - start_time).total_seconds() / 60,
                'trigger_reason': retraining_decision['reason'],
                'expected_improvement': retraining_decision['expected_improvement'],
                'training_results': training_results,
                'success': True
            }
            
            self.retraining_history.append(retraining_record)
            
            logger.info(f"Retraining completed successfully in {retraining_record['duration_minutes']:.2f} minutes")
            
            return retraining_record
            
        except Exception as e:
            error_record = {
                'timestamp': datetime.now(),
                'trigger_reason': retraining_decision['reason'],
                'error': str(e),
                'success': False
            }
            
            self.retraining_history.append(error_record)
            logger.error(f"Retraining failed: {e}")
            
            return error_record


class ModelRegistry:
    """Registry for tracking multiple models"""
    
    def __init__(self):
        self.monitors = {}
        self.retrainers = {}
        
    def register_model(self, model_id: str) -> ModelPerformanceMonitor:
        """Register a new model for monitoring"""
        
        monitor = ModelPerformanceMonitor(model_id)
        retrainer = AutoRetrainer(monitor)
        
        self.monitors[model_id] = monitor
        self.retrainers[model_id] = retrainer
        
        logger.info(f"Registered model for monitoring: {model_id}")
        
        return monitor
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get overall system health across all models"""
        
        health_summary = {
            'total_models': len(self.monitors),
            'models_needing_retraining': 0,
            'models_with_drift': 0,
            'avg_performance': 0.0,
            'model_details': {}
        }
        
        total_performance = 0
        
        for model_id, monitor in self.monitors.items():
            summary = monitor.get_performance_summary()
            should_retrain = monitor.should_retrain()[0]
            
            if should_retrain:
                health_summary['models_needing_retraining'] += 1
            
            if summary.get('drift_alerts', 0) > 0:
                health_summary['models_with_drift'] += 1
            
            performance = summary.get('avg_r2_score', 0)
            total_performance += performance
            
            health_summary['model_details'][model_id] = {
                'performance': performance,
                'should_retrain': should_retrain,
                'drift_alerts': summary.get('drift_alerts', 0),
                'trend': summary.get('performance_trend', 'unknown')
            }
        
        if len(self.monitors) > 0:
            health_summary['avg_performance'] = total_performance / len(self.monitors)
        
        return health_summary
    
    def export_monitoring_report(self, filepath: str) -> None:
        """Export comprehensive monitoring report"""
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'system_health': self.get_system_health(),
            'model_summaries': {}
        }
        
        for model_id, monitor in self.monitors.items():
            report['model_summaries'][model_id] = {
                'performance_summary': monitor.get_performance_summary(),
                'recent_alerts': monitor.drift_alerts[-10:],  # Last 10 alerts
                'retraining_history': self.retrainers[model_id].retraining_history[-5:]  # Last 5 retrainings
            }
        
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"Monitoring report exported to {filepath}")


# Global model registry instance
model_registry = ModelRegistry()