"""
Web Dashboard for SmartStockAI Monitoring
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
from datetime import datetime, timedelta
import json
import time

from smartstock_ai.data.loader import DataLoader
from smartstock_ai.monitoring.finops import FinOpsDashboard
from smartstock_ai.monitoring.model_monitor import ModelRegistry

# Page configuration
st.set_page_config(
    page_title="SmartStockAI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-metric {
        border-left-color: #2ca02c;
    }
    .warning-metric {
        border-left-color: #ff7f0e;
    }
    .error-metric {
        border-left-color: #d62728;
    }
</style>
""", unsafe_allow_html=True)

class SmartStockDashboard:
    def __init__(self):
        self.api_base_url = "http://localhost:8003"
        self.finops = self.load_finops_data()
        self.model_registry = ModelRegistry()
    
    def load_finops_data(self):
        """Load populated FinOps data"""
        try:
            import pickle
            with open("finops_data.pkl", "rb") as f:
                loaded_finops = pickle.load(f)
                print("✅ Loaded FinOps data with populated metrics")
                return loaded_finops
        except Exception as e:
            print(f"⚠️ Could not load FinOps data: {e}")
            # Fallback to default FinOps
            return FinOpsDashboard()
        
    def check_api_health(self):
        """Check if API is running"""
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=5)
            return response.status_code == 200, response.json() if response.status_code == 200 else None
        except:
            return False, None
    
    def get_model_status(self):
        """Get model status from API"""
        try:
            response = requests.get(f"{self.api_base_url}/api/v1/model/status", timeout=10)
            return response.json() if response.status_code == 200 else None
        except:
            return None
    
    def get_sample_forecast(self):
        """Get sample forecast to test API"""
        try:
            payload = {
                "sku_id": "Product_0001",
                "warehouse_id": "Whse_A",
                "forecast_days": 7,
                "model_type": "gradient_boosting"
            }
            response = requests.post(
                f"{self.api_base_url}/api/v1/forecast/sku/Product_0001",
                json=payload,
                timeout=30
            )
            return response.json() if response.status_code == 200 else None
        except:
            return None
    
    def get_alerts(self):
        """Get current alerts"""
        try:
            response = requests.get(f"{self.api_base_url}/api/v1/alerts?limit=50", timeout=10)
            return response.json() if response.status_code == 200 else None
        except:
            return None

def main():
    st.title("📊 SmartStockAI System Dashboard")
    st.markdown("**Real-time monitoring and performance analytics**")
    
    dashboard = SmartStockDashboard()
    
    # Sidebar
    st.sidebar.title("🔧 Dashboard Controls")
    
    # Auto-refresh option
    auto_refresh = st.sidebar.checkbox("Auto-refresh (30s)", value=False)
    if auto_refresh:
        time.sleep(30)
        st.rerun()
    
    # Manual refresh button
    if st.sidebar.button("🔄 Refresh Now"):
        st.rerun()
    
    # Navigation
    page = st.sidebar.selectbox(
        "📋 Select View",
        ["System Overview", "Model Performance", "FinOps Analytics", "API Testing", "Data Analytics"]
    )
    
    if page == "System Overview":
        show_system_overview(dashboard)
    elif page == "Model Performance":
        show_model_performance(dashboard)
    elif page == "FinOps Analytics":
        show_finops_analytics(dashboard)
    elif page == "API Testing":
        show_api_testing(dashboard)
    elif page == "Data Analytics":
        show_data_analytics(dashboard)

def show_system_overview(dashboard):
    """System overview page"""
    st.header("🎯 System Health Overview")
    
    # Check system status
    api_healthy, health_data = dashboard.check_api_health()
    model_status = dashboard.get_model_status()
    
    # Status indicators
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if api_healthy:
            st.markdown('<div class="metric-card success-metric"><h3>✅ API Status</h3><p>Healthy</p></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="metric-card error-metric"><h3>❌ API Status</h3><p>Offline</p></div>', unsafe_allow_html=True)
    
    with col2:
        if model_status and model_status.get('models', {}).get('gradient_boosting', {}).get('trained'):
            st.markdown('<div class="metric-card success-metric"><h3>🤖 GB Model</h3><p>Ready</p></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="metric-card warning-metric"><h3>🤖 GB Model</h3><p>Not Ready</p></div>', unsafe_allow_html=True)
    
    with col3:
        if model_status and model_status.get('models', {}).get('lstm', {}).get('trained'):
            st.markdown('<div class="metric-card success-metric"><h3>🧠 LSTM Model</h3><p>Ready</p></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="metric-card warning-metric"><h3>🧠 LSTM Model</h3><p>Not Ready</p></div>', unsafe_allow_html=True)
    
    with col4:
        if model_status and model_status.get('models', {}).get('anomaly_detector', {}).get('trained'):
            st.markdown('<div class="metric-card success-metric"><h3>🚨 Anomaly Det.</h3><p>Active</p></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="metric-card warning-metric"><h3>🚨 Anomaly Det.</h3><p>Inactive</p></div>', unsafe_allow_html=True)
    
    # System metrics
    if health_data:
        st.subheader("📈 System Metrics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.json(health_data)
        
        with col2:
            if model_status:
                st.json(model_status)
    
    # Recent alerts
    st.subheader("🚨 Recent Alerts")
    alerts_data = dashboard.get_alerts()
    
    if alerts_data and alerts_data.get('alerts'):
        alerts_df = pd.DataFrame(alerts_data['alerts'])
        
        # Alert summary
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Alerts", alerts_data.get('total_alerts', 0))
        with col2:
            st.metric("Urgent Alerts", alerts_data.get('urgent_alerts', 0))
        with col3:
            st.metric("Alert Rate", f"{(alerts_data.get('urgent_alerts', 0) / max(alerts_data.get('total_alerts', 1), 1) * 100):.1f}%")
        
        # Alert table
        if not alerts_df.empty:
            st.dataframe(alerts_df[['sku_id', 'warehouse_id', 'alert_type', 'alert_level', 'confidence_score', 'recommended_action']])
    else:
        st.info("No alerts available or API not responding")

def show_model_performance(dashboard):
    """Model performance monitoring"""
    st.header("🤖 Model Performance Analytics")
    
    model_status = dashboard.get_model_status()
    
    if model_status:
        # Model metrics
        models = model_status.get('models', {})
        
        for model_name, model_info in models.items():
            st.subheader(f"📊 {model_name.replace('_', ' ').title()} Model")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Status", "Trained" if model_info.get('trained') else "Not Trained")
            
            with col2:
                st.metric("Loaded", "Yes" if model_info.get('loaded') else "No")
            
            with col3:
                metrics = model_info.get('metrics')
                if metrics:
                    st.metric("Accuracy", f"{metrics.get('accuracy_score', 0):.3f}")
            
            # Detailed metrics
            if metrics:
                metrics_df = pd.DataFrame([{
                    'Metric': 'MAE',
                    'Value': f"{metrics.get('mae', 0):.2f}"
                }, {
                    'Metric': 'MAPE', 
                    'Value': f"{metrics.get('mape', 0):.2%}"
                }, {
                    'Metric': 'RMSE',
                    'Value': f"{metrics.get('rmse', 0):.2f}"
                }, {
                    'Metric': 'Training Duration',
                    'Value': f"{metrics.get('training_duration_minutes', 0):.2f} min"
                }])
                
                st.dataframe(metrics_df, use_container_width=True)
    
    # Performance trends (simulated)
    st.subheader("📈 Performance Trends")
    
    # Generate sample performance data
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
    performance_data = pd.DataFrame({
        'Date': dates,
        'Accuracy': np.random.normal(0.75, 0.05, len(dates)),
        'MAE': np.random.normal(3000, 500, len(dates)),
        'Predictions': np.random.randint(50, 200, len(dates))
    })
    
    # Performance charts
    col1, col2 = st.columns(2)
    
    with col1:
        fig_acc = px.line(performance_data, x='Date', y='Accuracy', title='Model Accuracy Over Time')
        fig_acc.add_hline(y=0.8, line_dash="dash", line_color="red", annotation_text="Target: 80%")
        st.plotly_chart(fig_acc, use_container_width=True)
    
    with col2:
        fig_mae = px.line(performance_data, x='Date', y='MAE', title='Mean Absolute Error Trend')
        st.plotly_chart(fig_mae, use_container_width=True)

def show_finops_analytics(dashboard):
    """FinOps and cost analytics"""
    st.header("💰 FinOps & Cost Analytics")
    
    # Get FinOps data
    finops_data = dashboard.finops.get_dashboard_data()
    
    # Cost summary
    st.subheader("💳 Cost Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Spending", f"£{finops_data['summary']['total_spending_gbp']:.2f}")
    
    with col2:
        st.metric("Daily Average", f"£{finops_data['summary']['daily_average_gbp']:.2f}")
    
    with col3:
        st.metric("Active Models", finops_data['summary']['active_models'])
    
    with col4:
        st.metric("Budget Alerts", finops_data['summary']['budget_alerts'])
    
    # ROI Analysis
    if finops_data['roi']:
        st.subheader("📊 ROI Analysis")
        
        roi_summary = finops_data['roi']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Average ROI", f"{roi_summary.get('average_roi', 0):.1f}%")
            st.metric("Total Investment", f"£{roi_summary.get('total_investment', 0):.2f}")
        
        with col2:
            st.metric("Total Savings", f"£{roi_summary.get('total_savings', 0):.2f}")
            st.metric("Positive ROI Models", f"{roi_summary.get('positive_roi_models', 0)}/{roi_summary.get('total_models', 0)}")
    
    # Cost trends (simulated)
    st.subheader("📈 Cost Trends")
    
    dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
    cost_data = pd.DataFrame({
        'Date': dates,
        'Training_Cost': np.random.exponential(2, len(dates)),
        'Inference_Cost': np.random.exponential(0.5, len(dates)),
        'Total_Cost': lambda x: x['Training_Cost'] + x['Inference_Cost']
    })
    cost_data['Total_Cost'] = cost_data['Training_Cost'] + cost_data['Inference_Cost']
    
    fig_costs = px.area(cost_data, x='Date', y=['Training_Cost', 'Inference_Cost'], 
                       title='Daily Cost Breakdown')
    st.plotly_chart(fig_costs, use_container_width=True)
    
    # Recommendations
    st.subheader("💡 Cost Optimization Recommendations")
    for rec in finops_data.get('recommendations', []):
        st.info(f"💡 {rec}")

def show_api_testing(dashboard):
    """API testing and validation"""
    st.header("🔧 API Testing & Validation")
    
    # API Health Check
    st.subheader("🏥 Health Check")
    
    api_healthy, health_data = dashboard.check_api_health()
    
    if api_healthy:
        st.success("✅ API is healthy and responding")
        st.json(health_data)
    else:
        st.error("❌ API is not responding. Please check if the service is running.")
        st.code("python smartstock_ai/api/main.py")
    
    # Test forecast endpoint
    st.subheader("🔮 Test Forecast Generation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        test_sku = st.text_input("SKU ID", value="Product_0001")
        test_warehouse = st.selectbox("Warehouse", ["Whse_A", "Whse_J", "Whse_C", "Whse_S"])
        forecast_days = st.slider("Forecast Days", 1, 30, 7)
    
    with col2:
        model_type = st.selectbox("Model Type", ["gradient_boosting", "lstm"])
        
        if st.button("🚀 Generate Test Forecast"):
            with st.spinner("Generating forecast..."):
                try:
                    payload = {
                        "sku_id": test_sku,
                        "warehouse_id": test_warehouse,
                        "forecast_days": forecast_days,
                        "model_type": model_type
                    }
                    
                    response = requests.post(
                        f"{dashboard.api_base_url}/api/v1/forecast/sku/{test_sku}",
                        json=payload,
                        timeout=60
                    )
                    
                    if response.status_code == 200:
                        forecast_data = response.json()
                        st.success("✅ Forecast generated successfully!")
                        
                        # Display forecast
                        if forecast_data.get('forecasts'):
                            forecasts_df = pd.DataFrame(forecast_data['forecasts'])
                            forecasts_df['forecast_date'] = pd.to_datetime(forecasts_df['forecast_date'])
                            
                            fig = px.line(forecasts_df, x='forecast_date', y='predicted_demand',
                                        title=f'Forecast for {test_sku} @ {test_warehouse}')
                            st.plotly_chart(fig, use_container_width=True)
                            
                            st.dataframe(forecasts_df)
                    else:
                        st.error(f"❌ API Error: {response.status_code}")
                        st.text(response.text)
                        
                except Exception as e:
                    st.error(f"❌ Request failed: {str(e)}")
    
    # Batch testing
    st.subheader("📦 Batch Processing Test")
    
    if st.button("🧪 Run Batch Test"):
        with st.spinner("Running batch test..."):
            batch_payload = {
                "requests": [
                    {"sku_id": "Product_0001", "warehouse_id": "Whse_A", "forecast_days": 7},
                    {"sku_id": "Product_0002", "warehouse_id": "Whse_J", "forecast_days": 7},
                    {"sku_id": "Product_0003", "warehouse_id": "Whse_C", "forecast_days": 7}
                ]
            }
            
            try:
                response = requests.post(
                    f"{dashboard.api_base_url}/api/v1/forecast/batch",
                    json=batch_payload,
                    timeout=120
                )
                
                if response.status_code == 200:
                    batch_data = response.json()
                    st.success(f"✅ Batch processing completed!")
                    st.metric("Successful Forecasts", batch_data.get('successful', 0))
                    st.metric("Failed Forecasts", batch_data.get('failed', 0))
                    
                    if batch_data.get('results'):
                        st.json(batch_data['results'][0])  # Show first result
                else:
                    st.error(f"❌ Batch test failed: {response.status_code}")
                    
            except Exception as e:
                st.error(f"❌ Batch test error: {str(e)}")

def show_data_analytics(dashboard):
    """Data analytics and insights"""
    st.header("📊 Data Analytics & Insights")
    
    try:
        # Load and analyze dataset
        loader = DataLoader()
        
        with st.spinner("Loading dataset..."):
            data = loader.load_data()
        
        st.success(f"✅ Loaded {len(data):,} records")
        
        # Dataset overview
        st.subheader("📋 Dataset Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", f"{len(data):,}")
        
        with col2:
            st.metric("Unique SKUs", f"{data['Product_Code'].nunique():,}")
        
        with col3:
            st.metric("Warehouses", data['Warehouse'].nunique())
        
        with col4:
            st.metric("Categories", data['Product_Category'].nunique())
        
        # Data quality
        st.subheader("🔍 Data Quality")
        
        missing_data = data.isnull().sum()
        if missing_data.sum() > 0:
            st.warning("⚠️ Missing data detected")
            st.dataframe(missing_data[missing_data > 0])
        else:
            st.success("✅ No missing data")
        
        # Demand distribution
        st.subheader("📈 Demand Distribution")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig_hist = px.histogram(data, x='Order_Demand', nbins=50, 
                                  title='Demand Distribution')
            st.plotly_chart(fig_hist, use_container_width=True)
        
        with col2:
            warehouse_demand = data.groupby('Warehouse')['Order_Demand'].sum().reset_index()
            fig_bar = px.bar(warehouse_demand, x='Warehouse', y='Order_Demand',
                           title='Total Demand by Warehouse')
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # Time series analysis
        st.subheader("📅 Time Series Analysis")
        
        data['Date'] = pd.to_datetime(data['Date'])
        daily_demand = data.groupby('Date')['Order_Demand'].sum().reset_index()
        
        fig_ts = px.line(daily_demand, x='Date', y='Order_Demand',
                        title='Daily Total Demand Over Time')
        st.plotly_chart(fig_ts, use_container_width=True)
        
        # Top products
        st.subheader("🏆 Top Products by Volume")
        
        top_products = data.groupby('Product_Code')['Order_Demand'].sum().nlargest(10).reset_index()
        fig_top = px.bar(top_products, x='Product_Code', y='Order_Demand',
                        title='Top 10 Products by Total Demand')
        st.plotly_chart(fig_top, use_container_width=True)
        
    except Exception as e:
        st.error(f"❌ Error loading data: {str(e)}")

if __name__ == "__main__":
    main()