"""
Populate FinOps with realistic sample data
"""
import sys
import os
from datetime import datetime, timedelta
import random

# Add current directory to Python path
sys.path.insert(0, '.')

def populate_finops_data():
    """Populate FinOps with realistic sample data"""
    print("💰 Populating FinOps with sample data...")
    
    try:
        from smartstock_ai.monitoring.finops import FinOpsDashboard, CostTracker, ROICalculator
        
        # Create FinOps dashboard
        finops = FinOpsDashboard()
        
        # Simulate historical training costs (last 30 days)
        models = ["gradient_boosting", "lstm_forecaster", "anomaly_detector"]
        
        for i in range(30):  # Last 30 days
            date = datetime.now() - timedelta(days=i)
            
            for model in models:
                # Simulate training costs
                if random.random() < 0.3:  # 30% chance of training on any day
                    duration = random.uniform(15, 120)  # 15-120 minutes
                    compute_type = random.choice(["cpu", "gpu", "premium"])
                    
                    cost = finops.cost_tracker.track_training_cost(
                        model_id=model,
                        duration_minutes=duration,
                        compute_type=compute_type
                    )
                    
                    # Backdate the record
                    finops.cost_tracker.cost_history[-1]["timestamp"] = date
                
                # Simulate daily inference costs
                predictions = random.randint(100, 2000)  # 100-2000 predictions per day
                inference_cost = finops.cost_tracker.track_inference_cost(
                    model_id=model,
                    prediction_count=predictions
                )
                
                # Backdate the record
                finops.cost_tracker.cost_history[-1]["timestamp"] = date
        
        # Calculate ROI for each model
        model_accuracies = {
            "gradient_boosting": 0.85,
            "lstm_forecaster": 0.78,
            "anomaly_detector": 0.92
        }
        
        for model, accuracy in model_accuracies.items():
            # Get total costs for this model
            model_records = [r for r in finops.cost_tracker.cost_history if r["model_id"] == model]
            training_cost = sum(r["cost_gbp"] for r in model_records if r["cost_type"] == "training")
            inference_cost = sum(r["cost_gbp"] for r in model_records if r["cost_type"] == "inference")
            
            # Calculate ROI
            roi_record = finops.roi_calculator.calculate_forecast_roi(
                model_id=model,
                training_cost=training_cost,
                inference_cost=inference_cost,
                accuracy_improvement=accuracy,
                inventory_value=500000  # £500k inventory value
            )
        
        # Get dashboard data
        dashboard_data = finops.get_dashboard_data()
        
        print("✅ FinOps data populated successfully!")
        print(f"📊 Total spending: £{dashboard_data['summary']['total_spending_gbp']:.2f}")
        print(f"📈 Active models: {dashboard_data['summary']['active_models']}")
        print(f"🎯 Average ROI: {dashboard_data['roi'].get('average_roi', 0):.1f}%")
        
        # Save the finops instance for the dashboard to use
        import pickle
        with open("finops_data.pkl", "wb") as f:
            pickle.dump(finops, f)
        
        print("💾 FinOps data saved to finops_data.pkl")
        
        return dashboard_data
        
    except Exception as e:
        print(f"❌ Error populating FinOps data: {e}")
        import traceback
        traceback.print_exc()
        return None

def update_dashboard_to_use_finops():
    """Update dashboard to load the populated FinOps data"""
    print("\n🔧 Updating dashboard to use populated FinOps data...")
    
    # Read current dashboard
    with open("smartstock_ai/dashboard/web_dashboard.py", "r") as f:
        content = f.read()
    
    # Add FinOps data loading
    finops_loader = '''
    def load_finops_data(self):
        """Load populated FinOps data"""
        try:
            import pickle
            with open("finops_data.pkl", "rb") as f:
                return pickle.load(f)
        except:
            # Fallback to default FinOps
            return FinOpsDashboard()
'''
    
    # Check if we need to add the loader
    if "load_finops_data" not in content:
        # Find the SmartStockDashboard class and add the method
        class_start = content.find("class SmartStockDashboard:")
        if class_start != -1:
            init_end = content.find("def ", class_start + content[class_start:].find("def __init__") + 50)
            if init_end != -1:
                new_content = content[:init_end] + finops_loader + "\n    " + content[init_end:]
                
                # Update the __init__ method to use loaded data
                new_content = new_content.replace(
                    "self.finops = FinOpsDashboard()",
                    "self.finops = self.load_finops_data()"
                )
                
                with open("smartstock_ai/dashboard/web_dashboard.py", "w") as f:
                    f.write(new_content)
                
                print("✅ Dashboard updated to use populated FinOps data")
            else:
                print("⚠️ Could not find insertion point in dashboard")
        else:
            print("⚠️ Could not find SmartStockDashboard class")
    else:
        print("✅ Dashboard already configured for FinOps data")

def main():
    print("💰 FinOps Data Population Script")
    print("=" * 40)
    
    # Populate data
    dashboard_data = populate_finops_data()
    
    if dashboard_data:
        # Update dashboard
        update_dashboard_to_use_finops()
        
        print("\n" + "=" * 40)
        print("🎉 FinOps is now populated with realistic data!")
        print("📊 Restart your dashboard to see the financial metrics")
        print("💡 Your FinOps section will now show:")
        print("   - Daily cost breakdowns")
        print("   - Model ROI calculations") 
        print("   - Budget alerts and recommendations")
        print("   - Cost optimization suggestions")

if __name__ == "__main__":
    main()