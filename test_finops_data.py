"""
Test if FinOps data is properly loaded
"""
import sys
import os
import pickle

# Add current directory to Python path
sys.path.insert(0, '.')

def test_finops_data():
    """Test the populated FinOps data"""
    print("🔍 Testing FinOps Data...")
    print("=" * 40)
    
    try:
        # Load the saved FinOps data
        with open("finops_data.pkl", "rb") as f:
            finops = pickle.load(f)
        
        print("✅ FinOps data file loaded successfully")
        
        # Get dashboard data
        dashboard_data = finops.get_dashboard_data()
        
        print(f"📊 Total Spending: £{dashboard_data['summary']['total_spending_gbp']:.2f}")
        print(f"📈 Active Models: {dashboard_data['summary']['active_models']}")
        print(f"🚨 Budget Alerts: {dashboard_data['summary']['budget_alerts']}")
        
        if dashboard_data['roi']:
            print(f"🎯 Average ROI: {dashboard_data['roi']['average_roi']:.1f}%")
            print(f"💰 Total Investment: £{dashboard_data['roi']['total_investment']:.2f}")
            print(f"💵 Total Savings: £{dashboard_data['roi']['total_savings']:.2f}")
        
        # Show recent costs
        if dashboard_data['costs']['model_breakdown']:
            print("\n📋 Model Cost Breakdown:")
            for model, costs in dashboard_data['costs']['model_breakdown'].items():
                if isinstance(costs, dict):
                    total = costs.get('total', 0)
                    print(f"   {model}: £{total:.2f}")
        
        print("\n✅ FinOps data is working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing FinOps data: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_dashboard_integration():
    """Test dashboard integration with FinOps"""
    print("\n🔧 Testing Dashboard Integration...")
    
    try:
        from smartstock_ai.dashboard.web_dashboard import SmartStockDashboard
        
        dashboard = SmartStockDashboard()
        
        # Test if FinOps data is loaded
        dashboard_data = dashboard.finops.get_dashboard_data()
        
        if dashboard_data['summary']['total_spending_gbp'] > 0:
            print("✅ Dashboard successfully loaded FinOps data")
            print(f"   Total spending: £{dashboard_data['summary']['total_spending_gbp']:.2f}")
            return True
        else:
            print("❌ Dashboard loaded empty FinOps data")
            return False
            
    except Exception as e:
        print(f"❌ Error testing dashboard integration: {e}")
        return False

def main():
    print("🧪 FinOps Data Test Suite")
    print("=" * 40)
    
    # Test 1: FinOps data file
    data_ok = test_finops_data()
    
    # Test 2: Dashboard integration
    dashboard_ok = test_dashboard_integration()
    
    print("\n" + "=" * 40)
    if data_ok and dashboard_ok:
        print("🎉 All tests passed! FinOps should show real data in dashboard")
        print("💡 Restart your dashboard to see the populated metrics")
    else:
        print("⚠️ Some tests failed. FinOps data may not display correctly")

if __name__ == "__main__":
    main()