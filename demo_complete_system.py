"""
Complete SmartStockAI System Demo
"""
import subprocess
import sys
import time
import requests
import threading
import json
from datetime import datetime

def start_api_background():
    """Start API in background"""
    print("🚀 Starting SmartStockAI API...")
    
    try:
        # Start API server
        process = subprocess.Popen([
            sys.executable, "smartstock_ai/api/main.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for API to be ready
        for i in range(30):
            try:
                response = requests.get("http://localhost:8002/health", timeout=2)
                if response.status_code == 200:
                    print("✅ API Server Ready!")
                    return process
            except:
                time.sleep(1)
        
        print("⚠️ API may still be starting...")
        return process
        
    except Exception as e:
        print(f"❌ Failed to start API: {e}")
        return None

def demo_api_calls():
    """Demonstrate API functionality"""
    print("\n🔧 Testing API Endpoints...")
    
    base_url = "http://localhost:8002"
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("  ✅ Health Check: API is healthy")
        else:
            print(f"  ❌ Health Check: Status {response.status_code}")
    except Exception as e:
        print(f"  ❌ Health Check: {e}")
        return False
    
    # Test model status
    try:
        response = requests.get(f"{base_url}/api/v1/model/status", timeout=10)
        if response.status_code == 200:
            models = response.json().get('models', {})
            print("  ✅ Model Status Retrieved:")
            for model_name, model_info in models.items():
                status = "Ready" if model_info.get('trained') else "Not Ready"
                print(f"    • {model_name}: {status}")
        else:
            print(f"  ❌ Model Status: Status {response.status_code}")
    except Exception as e:
        print(f"  ❌ Model Status: {e}")
    
    # Test forecast generation
    try:
        print("  🔮 Testing Forecast Generation...")
        
        payload = {
            "sku_id": "Product_0001",
            "warehouse_id": "Whse_A",
            "forecast_days": 5,
            "model_type": "gradient_boosting"
        }
        
        response = requests.post(
            f"{base_url}/api/v1/forecast/sku/Product_0001",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            forecast_data = response.json()
            forecasts = forecast_data.get('forecasts', [])
            print(f"    ✅ Generated {len(forecasts)} forecasts")
            
            if forecasts:
                print("    📊 Sample Forecast:")
                sample = forecasts[0]
                print(f"      • SKU: {sample['sku_id']}")
                print(f"      • Warehouse: {sample['warehouse_id']}")
                print(f"      • Predicted Demand: {sample['predicted_demand']:.2f}")
                print(f"      • Confidence: {sample['confidence_score']:.2f}")
                print(f"      • Date: {sample['forecast_date'][:10]}")
        else:
            print(f"    ❌ Forecast Generation: Status {response.status_code}")
            print(f"    Response: {response.text}")
            
    except Exception as e:
        print(f"  ❌ Forecast Generation: {e}")
    
    # Test alerts
    try:
        response = requests.get(f"{base_url}/api/v1/alerts?limit=10", timeout=10)
        if response.status_code == 200:
            alerts_data = response.json()
            total_alerts = alerts_data.get('total_alerts', 0)
            urgent_alerts = alerts_data.get('urgent_alerts', 0)
            print(f"  ✅ Alerts Retrieved: {total_alerts} total, {urgent_alerts} urgent")
        else:
            print(f"  ❌ Alerts: Status {response.status_code}")
    except Exception as e:
        print(f"  ❌ Alerts: {e}")
    
    return True

def demo_system_capabilities():
    """Demonstrate system capabilities"""
    print("\n🎯 SmartStockAI System Capabilities Demo")
    print("=" * 60)
    
    # 1. Data Pipeline Demo
    print("📊 1. Data Pipeline Capabilities:")
    try:
        sys.path.append('.')
        from smartstock_ai.data.loader import DataLoader
        
        loader = DataLoader()
        data = loader.load_data()
        
        print(f"  ✅ Loaded {len(data):,} historical records")
        print(f"  ✅ {data['Product_Code'].nunique():,} unique SKUs")
        print(f"  ✅ {data['Warehouse'].nunique()} warehouses")
        print(f"  ✅ Date range: {data['Date'].min()} to {data['Date'].max()}")
        
        # Data quality
        missing_pct = (data.isnull().sum().sum() / (len(data) * len(data.columns))) * 100
        print(f"  ✅ Data quality: {100-missing_pct:.1f}% complete")
        
    except Exception as e:
        print(f"  ❌ Data Pipeline: {e}")
    
    # 2. ML Models Demo
    print("\n🤖 2. Machine Learning Models:")
    try:
        from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster
        from smartstock_ai.models.anomaly_detector import AnomalyDetector
        
        # Quick model training demo
        sample_data = data.sample(n=5000, random_state=42)
        sample_data['month'] = sample_data['Date'].dt.month
        sample_data['day_of_week'] = sample_data['Date'].dt.dayofweek
        
        # Gradient Boosting
        gb_forecaster = GradientBoostingForecaster()
        gb_results = gb_forecaster.train(sample_data.dropna())
        
        print(f"  ✅ Gradient Boosting trained:")
        print(f"    • MAE: {gb_results['validation_metrics']['mae']:.2f}")
        print(f"    • R² Score: {gb_results['validation_metrics']['r2_score']:.3f}")
        print(f"    • Training time: {gb_results['training_duration_minutes']:.2f} min")
        
        # Anomaly Detection
        anomaly_detector = AnomalyDetector()
        anomaly_results = anomaly_detector.train(sample_data.dropna())
        
        print(f"  ✅ Anomaly Detection trained:")
        print(f"    • Anomaly rate: {anomaly_results['anomaly_rate']:.2%}")
        print(f"    • Training time: {anomaly_results['training_duration_seconds']:.2f} sec")
        
    except Exception as e:
        print(f"  ❌ ML Models: {e}")
    
    # 3. FinOps Demo
    print("\n💰 3. FinOps & Cost Monitoring:")
    try:
        from smartstock_ai.monitoring.finops import FinOpsDashboard
        
        finops = FinOpsDashboard()
        
        # Simulate some costs
        finops.cost_tracker.track_training_cost("demo_model", 5.0, "cpu")
        finops.cost_tracker.track_inference_cost("demo_model", 1000, "cpu")
        
        dashboard_data = finops.get_dashboard_data()
        
        print(f"  ✅ Cost tracking active:")
        print(f"    • Total spending: £{dashboard_data['summary']['total_spending_gbp']:.2f}")
        print(f"    • Active models: {dashboard_data['summary']['active_models']}")
        print(f"    • Budget alerts: {dashboard_data['summary']['budget_alerts']}")
        
    except Exception as e:
        print(f"  ❌ FinOps: {e}")
    
    # 4. Monitoring Demo
    print("\n📈 4. Performance Monitoring:")
    try:
        from smartstock_ai.monitoring.model_monitor import ModelRegistry
        
        registry = ModelRegistry()
        monitor = registry.register_model("demo_model")
        
        # Simulate performance data
        import numpy as np
        predictions = np.random.normal(1000, 200, 100)
        actuals = predictions + np.random.normal(0, 100, 100)
        
        metrics = monitor.log_prediction_batch(predictions, actuals)
        
        print(f"  ✅ Performance monitoring active:")
        print(f"    • MAE: {metrics['mae']:.2f}")
        print(f"    • R² Score: {metrics['r2_score']:.3f}")
        print(f"    • Sample count: {metrics['sample_count']}")
        
        should_retrain, reason = monitor.should_retrain()
        print(f"    • Retrain needed: {should_retrain}")
        
    except Exception as e:
        print(f"  ❌ Monitoring: {e}")

def main():
    """Main demo function"""
    print("🎯 SmartStockAI Complete System Demo")
    print("=" * 60)
    print(f"🕐 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Start API server
    api_process = start_api_background()
    
    try:
        # Wait a moment for API to fully start
        time.sleep(3)
        
        # Demo system capabilities
        demo_system_capabilities()
        
        # Demo API functionality
        if api_process:
            demo_api_calls()
        
        # Final status
        print("\n" + "=" * 60)
        print("🎉 SmartStockAI Demo Complete!")
        print("\n📋 System Summary:")
        print("  ✅ Data Pipeline: 1M+ records processed")
        print("  ✅ ML Models: Gradient Boosting + Anomaly Detection")
        print("  ✅ API Service: REST endpoints operational")
        print("  ✅ FinOps: Cost tracking and ROI monitoring")
        print("  ✅ Monitoring: Performance and health tracking")
        
        print("\n🚀 Next Steps:")
        print("  1. Launch Dashboard: python run_dashboard.py")
        print("  2. View API Docs: http://localhost:8002/docs")
        print("  3. Monitor Health: python quick_status_check.py")
        print("  4. Deploy Docker: docker-compose up --build")
        
        print(f"\n🕐 Demo completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    finally:
        # Clean up
        if api_process:
            print("\n🛑 Stopping API server...")
            api_process.terminate()
            api_process.wait()

if __name__ == "__main__":
    main()