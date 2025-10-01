"""
Integration test for anomaly detection with actual dataset
"""
import sys
sys.path.append('.')

from smartstock_ai.data.loader import DataLoader
from smartstock_ai.models.anomaly_detector import AnomalyDetector, RealTimeAnomalyMonitor
import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Test anomaly detection with actual dataset"""
    print("Testing Anomaly Detection for Stock Alerts...")
    print("=" * 60)
    
    # Load dataset
    loader = DataLoader()
    data = loader.load_data()
    
    # Take sample for faster processing
    sample_data = data.sample(n=min(20000, len(data)), random_state=42)
    sample_data = sample_data.sort_values(['Product_Code', 'Warehouse', 'Date'])
    
    print(f"Working with {len(sample_data):,} records")
    
    # Initialize anomaly detector
    detector = AnomalyDetector(contamination=0.05)  # Expect 5% anomalies
    
    # Train detector
    print("\n1. Training Anomaly Detection Model...")
    training_results = detector.train(sample_data)
    
    print(f"Training Results:")
    print(f"  Duration: {training_results['training_duration_seconds']:.2f} seconds")
    print(f"  Total samples: {training_results['total_samples']:,}")
    print(f"  Detected anomalies: {training_results['detected_anomalies']:,}")
    print(f"  Anomaly rate: {training_results['anomaly_rate']:.2%}")
    print(f"  Features used: {training_results['feature_count']}")
    
    # Detect anomalies in test data
    print("\n2. Detecting Anomalies...")
    test_data = sample_data.tail(5000)  # Use recent data for testing
    anomaly_results = detector.detect_anomalies(test_data)
    
    if len(anomaly_results) > 0:
        n_anomalies = anomaly_results['is_anomaly'].sum()
        print(f"Found {n_anomalies} anomalies in {len(anomaly_results)} test samples ({n_anomalies/len(anomaly_results):.2%})")
        
        # Show top anomalies
        top_anomalies = anomaly_results[anomaly_results['is_anomaly']].nlargest(5, 'anomaly_confidence')
        print("\nTop 5 Anomalies:")
        for _, row in top_anomalies.iterrows():
            print(f"  {row['Product_Code']} @ {row['Warehouse']}: Demand={row['Order_Demand']:.0f}, "
                  f"Avg={row['demand_rolling_mean_30']:.0f}, Confidence={row['anomaly_confidence']:.3f}")
    
    # Generate stock alerts
    print("\n3. Generating Stock Alerts...")
    
    # Simulate current stock levels
    current_stock = {}
    for (product, warehouse), group in test_data.groupby(['Product_Code', 'Warehouse']):
        avg_demand = group['Order_Demand'].mean()
        # Simulate varying stock levels (some low, some adequate)
        stock_level = avg_demand * np.random.uniform(0.5, 15.0)  # 0.5 to 15 days of stock
        current_stock[f"{product}_{warehouse}"] = stock_level
    
    alerts = detector.generate_stock_alerts(test_data, current_stock)
    
    print(f"Generated {len(alerts)} stock alerts")
    
    # Analyze alerts by type
    alert_types = {}
    urgent_alerts = []
    
    for alert in alerts:
        alert_types[alert.alert_type] = alert_types.get(alert.alert_type, 0) + 1
        if alert.is_urgent():
            urgent_alerts.append(alert)
    
    print(f"\nAlert Types:")
    for alert_type, count in alert_types.items():
        print(f"  {alert_type}: {count}")
    
    print(f"\nUrgent Alerts: {len(urgent_alerts)}")
    
    # Show sample alerts
    print(f"\nSample Alerts:")
    for i, alert in enumerate(alerts[:5]):
        print(f"  {i+1}. {alert.alert_type.upper()}")
        print(f"     SKU: {alert.sku_id} @ {alert.warehouse_id}")
        print(f"     Predicted Demand: {alert.predicted_demand:.2f}")
        print(f"     Confidence: {alert.confidence_score:.2f}")
        print(f"     Action: {alert.recommended_action}")
        print(f"     Urgent: {alert.is_urgent()}")
        if alert.cost_impact:
            print(f"     Cost Impact: ${alert.cost_impact:.2f}")
        print()
    
    # Test real-time monitoring
    print("4. Testing Real-Time Monitoring...")
    
    def alert_callback(urgent_alerts):
        print(f"🚨 URGENT: {len(urgent_alerts)} critical alerts generated!")
        for alert in urgent_alerts:
            print(f"   - {alert.alert_type}: {alert.sku_id} @ {alert.warehouse_id}")
    
    monitor = RealTimeAnomalyMonitor(detector, alert_callback)
    
    # Simulate new data stream
    new_data = test_data.tail(100)
    real_time_alerts = monitor.process_new_data(new_data, current_stock)
    
    # Get alert summary
    summary = monitor.get_alert_summary(hours=24)
    print(f"\n24-Hour Alert Summary:")
    print(f"  Total alerts: {summary['total_alerts']}")
    print(f"  Alert types: {summary['alert_types']}")
    
    # Save model
    try:
        model_path = "models/anomaly_detector.pkl"
        detector.save_model(model_path)
        print(f"\n💾 Model saved to {model_path}")
    except Exception as e:
        print(f"❌ Could not save model: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Anomaly Detection Testing Completed!")
    print(f"📊 Summary:")
    print(f"   - Trained on {training_results['total_samples']:,} samples")
    print(f"   - Detected {training_results['anomaly_rate']:.2%} anomaly rate")
    print(f"   - Generated {len(alerts)} stock alerts")
    print(f"   - {len(urgent_alerts)} urgent alerts requiring immediate action")

if __name__ == "__main__":
    main()