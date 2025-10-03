"""
Unit tests for performance monitoring.
"""
import pytest
import numpy as np
from smartstock_ai.monitoring.performance_monitor import PerformanceMonitor
from smartstock_ai.data.models import ModelMetrics


def test_calculate_accuracy():
    """Test accuracy calculation."""
    monitor = PerformanceMonitor()
    y_true = np.array([100, 200, 150, 180])
    y_pred = np.array([95, 210, 145, 175])
    
    accuracy = monitor.calculate_accuracy(y_true, y_pred)
    assert 0 <= accuracy <= 1


def test_drift_detection_ks():
    """Test KS drift detection."""
    monitor = PerformanceMonitor()
    ref_data = np.random.normal(100, 10, 1000)
    cur_data = np.random.normal(100, 10, 1000)
    
    drift, p_value = monitor.detect_drift_ks_test(ref_data, cur_data)
    assert isinstance(drift, (bool, np.bool_))
    assert 0 <= p_value <= 1


def test_drift_detection_psi():
    """Test PSI drift detection."""
    monitor = PerformanceMonitor()
    ref_data = np.random.normal(100, 10, 1000)
    cur_data = np.random.normal(120, 10, 1000)
    
    drift, psi = monitor.detect_drift_psi(ref_data, cur_data)
    assert isinstance(drift, (bool, np.bool_))
    assert psi >= 0


def test_needs_retraining():
    """Test retraining trigger."""
    monitor = PerformanceMonitor(accuracy_threshold=0.8)
    
    low_metrics = ModelMetrics(
        model_id="test", accuracy_score=0.75, mae=10, mape=0.05,
        training_cost=100, inference_cost=10
    )
    assert monitor.needs_retraining(low_metrics) is True
    
    high_metrics = ModelMetrics(
        model_id="test", accuracy_score=0.85, mae=5, mape=0.03,
        training_cost=100, inference_cost=10
    )
    assert monitor.needs_retraining(high_metrics) is False
