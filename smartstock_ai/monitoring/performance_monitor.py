"""
Model performance monitoring and drift detection.
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from datetime import datetime
from smartstock_ai.data.models import ModelMetrics


class PerformanceMonitor:
    """Monitor model performance and detect drift."""
    
    def __init__(self, accuracy_threshold: float = 0.8):
        """Initialize performance monitor."""
        self.accuracy_threshold = accuracy_threshold
        self.performance_history = []
    
    def calculate_accuracy(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate model accuracy against actual demand."""
        mae = np.mean(np.abs(y_true - y_pred))
        mape = np.mean(np.abs((y_true - y_pred) / np.maximum(y_true, 1)))
        accuracy = 1 - min(mape, 1.0)
        return accuracy
    
    def detect_drift_ks_test(self, reference_data: np.ndarray, current_data: np.ndarray, 
                            threshold: float = 0.05) -> Tuple[bool, float]:
        """Detect drift using Kolmogorov-Smirnov test (simplified implementation)."""
        # Simplified KS test without scipy
        ref_sorted = np.sort(reference_data)
        cur_sorted = np.sort(current_data)
        
        # Calculate empirical CDFs
        n_ref = len(ref_sorted)
        n_cur = len(cur_sorted)
        
        # Combine and sort all data points
        all_data = np.concatenate([ref_sorted, cur_sorted])
        all_data_sorted = np.sort(all_data)
        
        # Calculate max difference between CDFs
        max_diff = 0
        for value in all_data_sorted:
            cdf_ref = np.sum(ref_sorted <= value) / n_ref
            cdf_cur = np.sum(cur_sorted <= value) / n_cur
            max_diff = max(max_diff, abs(cdf_ref - cdf_cur))
        
        # Approximate p-value (simplified)
        p_value = np.exp(-2 * max_diff**2 * (n_ref * n_cur) / (n_ref + n_cur))
        drift_detected = p_value < threshold
        
        return drift_detected, p_value
    
    def detect_drift_psi(self, reference_data: np.ndarray, current_data: np.ndarray,
                        threshold: float = 0.2) -> Tuple[bool, float]:
        """Detect drift using Population Stability Index (PSI)."""
        bins = np.histogram_bin_edges(reference_data, bins=10)
        ref_hist, _ = np.histogram(reference_data, bins=bins)
        cur_hist, _ = np.histogram(current_data, bins=bins)
        
        ref_pct = (ref_hist + 1) / (len(reference_data) + 10)
        cur_pct = (cur_hist + 1) / (len(current_data) + 10)
        
        psi = np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct))
        drift_detected = psi > threshold
        return drift_detected, psi
    
    def needs_retraining(self, metrics: ModelMetrics) -> bool:
        """Check if model needs retraining based on accuracy threshold."""
        return metrics.accuracy_score < self.accuracy_threshold
    
    def track_performance(self, metrics: ModelMetrics) -> None:
        """Track model performance over time."""
        self.performance_history.append({
            'timestamp': datetime.utcnow(),
            'accuracy': metrics.accuracy_score,
            'mae': metrics.mae,
            'mape': metrics.mape
        })
