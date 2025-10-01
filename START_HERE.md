# 🚀 SmartStockAI - Complete Starting Guide

**Follow these steps to get SmartStockAI running from scratch!**

## 📋 Prerequisites Check

Before starting, ensure you have:
- ✅ **Python 3.11+** installed
- ✅ **Your dataset** in `dataset/archive (1)/Historical Product Demand.csv`
- ✅ **Internet connection** (for package installation)

---

## 🎯 **STEP 1: Install Dependencies**

```bash
# Install required packages
pip install -r requirements.txt
```

**Expected output:** Package installation messages
**If errors:** Try `pip install --upgrade pip` first

---

## 🎯 **STEP 2: Quick System Check**

```bash
# Check if everything is ready
python quick_status_check.py
```

**Expected output:**
```
🎯 SmartStockAI Quick Status Check
==================================================
📊 Checking Data Availability...
  ✅ Dataset is available
    • Records: 1,038,106
    • SKUs: 2,160
    • Warehouses: 4

🐳 Checking Docker Readiness...
  ✅ Docker files are ready

🤖 Checking Saved Models...
  ⚠️ No saved models found
  💡 Train models with: python test_complete_system.py
```

---

## 🎯 **STEP 3: Train Models & Test System**

```bash
# Train all models and test complete system
python test_complete_system.py
```

**Expected output:**
```
🚀 SmartStockAI Complete System Test
============================================================
1. Loading Data...
   ✅ Loaded 10,000 records

2. Training Gradient Boosting Model...
   ✅ Model trained - MAE: 6331.13
   💰 Training cost: £0.00

3. Generating Forecasts...
   ✅ Generated 100 forecasts
   💰 Inference cost: £0.0010

4. Calculating ROI...
   ✅ ROI: -100.0%
   💰 Estimated savings: £0.00

5. Training Anomaly Detection...
   ✅ Detected 992 anomalies
   🚨 Generated 0 urgent alerts

🎉 SmartStockAI System Test Complete!
✅ Ready for Production Deployment!
```

---

## 🎯 **STEP 4: Start API Server**

**Open a NEW terminal/command prompt** and run:

```bash
# Start the API server
python smartstock_ai/api/main.py
```

**Expected output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal open!** The API server needs to stay running.

---

## 🎯 **STEP 5: Launch Dashboard**

**Open ANOTHER new terminal/command prompt** and run:

```bash
# Launch the web dashboard
python run_dashboard.py
```

**Expected output:**
```
📦 Installing Streamlit...
📊 Starting SmartStockAI Dashboard...
Dashboard will open at: http://localhost:8501
```

**Your browser should automatically open to the dashboard!**

---

## 🎯 **STEP 6: Verify Everything Works**

### **Check API Status:**
- Open: http://localhost:8000
- You should see: `{"status":"healthy","timestamp":"..."}`

### **Check Dashboard:**
- Open: http://localhost:8501
- You should see the SmartStockAI Dashboard with:
  - ✅ API Status: Healthy
  - ✅ GB Model: Ready
  - 🚨 Anomaly Detection: Active

### **Test Forecasting:**
1. Go to **"API Testing"** tab in dashboard
2. Click **"🚀 Generate Test Forecast"**
3. You should see a forecast chart and data table

---

## 🎯 **STEP 7: Run Complete Demo (Optional)**

**In a third terminal:**

```bash
# Run complete system demonstration
python demo_complete_system.py
```

This will show all system capabilities working together.

---

## 🔧 **Troubleshooting**

### **Problem: "Module not found" errors**
**Solution:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### **Problem: API not starting**
**Solution:**
```bash
# Check if port 8000 is free
netstat -an | findstr :8000

# If busy, kill the process or use different port
```

### **Problem: Dashboard not opening**
**Solution:**
```bash
# Manually open browser to:
http://localhost:8501
```

### **Problem: No forecasts generated**
**Solution:**
```bash
# Retrain models
python test_complete_system.py

# Restart API
python smartstock_ai/api/main.py
```

---

## 📊 **What You Should See Working:**

### **1. Dashboard Overview Page:**
- 🟢 **API Status**: Healthy
- 🟢 **GB Model**: Ready
- 🟢 **LSTM Model**: Ready (or Warning if not trained)
- 🟢 **Anomaly Detection**: Active

### **2. Model Performance Page:**
- Model accuracy metrics
- Performance trend charts
- Training duration information

### **3. API Testing Page:**
- Successful forecast generation
- Response time < 5 seconds
- Forecast charts displaying

### **4. Data Analytics Page:**
- Dataset overview (1M+ records)
- Demand distribution charts
- Time series analysis

---

## 🎉 **Success Indicators:**

You know everything is working perfectly when:

✅ **Quick status check shows:** `System Status: FULLY OPERATIONAL`
✅ **Dashboard loads** without errors
✅ **API responds** at http://localhost:8000
✅ **Forecasts generate** successfully in dashboard
✅ **All health indicators** are green

---

## 🚀 **Next Steps After Setup:**

### **For Development:**
```bash
# Run unit tests
python -m pytest tests/ -v

# Test individual components
python test_gradient_boosting_integration.py
python test_anomaly_integration.py
```

### **For Production:**
```bash
# Deploy with Docker
docker-compose up --build

# Access at:
# - API: http://localhost:8000
# - Dashboard: http://localhost:8501
```

### **For Monitoring:**
```bash
# Continuous health monitoring
python monitoring/health_check.py

# Check system status anytime
python quick_status_check.py
```

---

## 📞 **Need Help?**

If you encounter issues:

1. **Check the logs** in the terminal where API is running
2. **Run health check:** `python quick_status_check.py`
3. **Restart everything:**
   - Stop API (Ctrl+C)
   - Stop Dashboard (Ctrl+C)
   - Run `python test_complete_system.py`
   - Restart API and Dashboard

---

## 🎯 **Quick Command Reference:**

```bash
# Essential commands (run in order):
pip install -r requirements.txt          # Install packages
python quick_status_check.py            # Check system
python test_complete_system.py          # Train models
python smartstock_ai/api/main.py        # Start API (keep running)
python run_dashboard.py                 # Start dashboard (new terminal)

# Verification commands:
curl http://localhost:8000/health        # Test API
python demo_complete_system.py          # Full demo
python monitoring/health_check.py       # Health audit
```

---

**🎉 You're now ready to use SmartStockAI for AI-powered demand forecasting!**