"""
Integration test for data models with actual dataset
"""
import sys
sys.path.append('.')

from smartstock_ai.data.loader import DataLoader
from smartstock_ai.data.models import (
    DataModelFactory, DataModelValidator, ForecastType, AlertLevel
)
from datetime import datetime, timedelta
import pandas as pd

def main():
    """Test data models with actual dataset"""
    print("Testing SmartStockAI Data Models Integration...")
    print("=" * 60)
    
    # Load actual dataset
    loader = DataLoader()
    data = loader.load_data()
    
    print(f"Loaded {len(data):,} records from dataset")
    
    # Test 1: Create HistoricalDemand objects from dataset
    print("\n1. Creating HistoricalDemand objects from dataset...")
    sample_data = data.head(100)  # Use first 100 records for testing
    
    historical_demands = []
    for _, row in sample_data.iterrows():
        try:
            demand = DataModelFactory.create_historical_demand_from_df(row)
            historical_demands.append(demand)
        except Exception as e:
            print(f"Error creating demand record: {e}")
    
    print(f"Successfully created {len(historical_demands)} HistoricalDemand objects")
    
    # Test 2: Validate historical data batch
    print("\n2. Validating historical data batch...")
    validation_results = DataModelValidator.validate_historical_data_batch(historical_demands)
    
    print(f"Total records: {validation_results['total_records']}")
    print(f"Valid records: {validation_results['valid_records']}")
    print(f"Invalid records: {validation_results['invalid_records']}")
    if validation_results['date_range']:
        print(f"Date range: {validation_results['date_range']['start']} to {validation_results['date_range']['end']}")
    
    # Test 3: Create sample forecasts for top products
    print("\n3. Creating sample forecasts for top products...")
    top_products = data['Product_Code'].value_counts().head(5)
    
    forecasts = []
    for product_code, count in top_products.items():
        # Get a warehouse for this product
        product_data = data[data['Product_Code'] == product_code]
        warehouse = product_data['Warehouse'].iloc[0]
        
        # Calculate average demand as baseline prediction
        avg_demand = product_data['Order_Demand'].mean()
        
        # Create forecast for tomorrow
        forecast_date = datetime.now() + timedelta(days=1)
        
        forecast = DataModelFactory.create_sku_forecast(
            sku_id=product_code,
            warehouse_id=warehouse,
            forecast_date=forecast_date,
            predicted_demand=avg_demand,
            confidence_score=0.75,
            model_version="v1.0_test",
            forecast_type=ForecastType.SHORT_TERM
        )
        
        forecasts.append(forecast)
        print(f"  {product_code} @ {warehouse}: {avg_demand:.2f} units (confidence: 75%)")
    
    # Test 4: Validate forecast batch
    print("\n4. Validating forecast batch...")
    forecast_validation = DataModelValidator.validate_forecast_batch(forecasts)
    
    print(f"Total forecasts: {forecast_validation['total_forecasts']}")
    print(f"Valid forecasts: {forecast_validation['valid_forecasts']}")
    print(f"High confidence forecasts: {forecast_validation['high_confidence_forecasts']}")
    
    # Test 5: Create sample stock alerts
    print("\n5. Creating sample stock alerts...")
    alerts = []
    
    for forecast in forecasts[:3]:  # Create alerts for first 3 forecasts
        # Simulate different alert scenarios
        if forecast.predicted_demand > 1000:
            alert = DataModelFactory.create_stock_alert(
                sku_id=forecast.sku_id,
                warehouse_id=forecast.warehouse_id,
                alert_type="surge",
                predicted_demand=forecast.predicted_demand,
                confidence_score=forecast.confidence_score,
                recommended_action="Increase stock levels to handle surge demand",
                current_stock=forecast.predicted_demand * 0.5,  # Simulate 50% stock
                cost_impact=forecast.predicted_demand * 2.5  # Simulate cost impact
            )
        else:
            alert = DataModelFactory.create_stock_alert(
                sku_id=forecast.sku_id,
                warehouse_id=forecast.warehouse_id,
                alert_type="replenishment",
                predicted_demand=forecast.predicted_demand,
                confidence_score=forecast.confidence_score,
                recommended_action="Monitor stock levels and reorder when needed",
                current_stock=forecast.predicted_demand * 1.2,  # Simulate adequate stock
                cost_impact=None
            )
        
        alerts.append(alert)
        print(f"  Alert: {alert.alert_type} for {alert.sku_id} @ {alert.warehouse_id} ({alert.alert_level.value})")
    
    # Test 6: Demonstrate model serialization
    print("\n6. Testing model serialization...")
    
    # Convert models to dictionaries (for API responses)
    sample_forecast = forecasts[0]
    sample_alert = alerts[0]
    sample_demand = historical_demands[0]
    
    print("Sample forecast as dict:")
    forecast_dict = sample_forecast.to_dict()
    for key, value in forecast_dict.items():
        print(f"  {key}: {value}")
    
    print("\nSample alert as dict:")
    alert_dict = sample_alert.to_dict()
    for key, value in alert_dict.items():
        print(f"  {key}: {value}")
    
    # Test 7: Warehouse-level analysis
    print("\n7. Warehouse-level analysis...")
    
    from smartstock_ai.data.models import WarehouseMetrics
    
    for warehouse in data['Warehouse'].unique():
        warehouse_data = data[data['Warehouse'] == warehouse]
        
        metrics = WarehouseMetrics(
            warehouse_id=warehouse,
            total_skus=warehouse_data['Product_Code'].nunique(),
            active_skus=warehouse_data['Product_Code'].nunique(),  # Assume all are active
            avg_forecast_accuracy=0.82,  # Simulated accuracy
            total_demand_volume=warehouse_data['Order_Demand'].sum(),
            stockout_incidents=5,  # Simulated
            overstock_incidents=3,  # Simulated
            cost_savings=10000.0  # Simulated
        )
        
        print(f"\n{warehouse} Metrics:")
        print(f"  Total SKUs: {metrics.total_skus:,}")
        print(f"  SKU Utilization: {metrics.get_sku_utilization_rate():.2%}")
        print(f"  Total Demand Volume: {metrics.total_demand_volume:,.0f}")
        print(f"  Incident Rate: {metrics.get_incident_rate():.4f}")
    
    print("\n" + "=" * 60)
    print("Data models integration test completed successfully!")
    print(f"✅ Created {len(historical_demands)} historical demand records")
    print(f"✅ Generated {len(forecasts)} forecasts")
    print(f"✅ Created {len(alerts)} stock alerts")
    print(f"✅ Analyzed {data['Warehouse'].nunique()} warehouses")

if __name__ == "__main__":
    main()