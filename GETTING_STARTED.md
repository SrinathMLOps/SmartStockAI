# 🎯 SmartStockAI - Getting Started Guide

## 🚀 **3 Ways to Start SmartStockAI:**

### **🎯 Method 1: One-Click Launch (Windows)**
```bash
# Double-click this file:
start_smartstock.bat
```
**This will automatically:**
- Install dependencies
- Check system status  
- Train models
- Start API server
- Launch dashboard

### **🎯 Method 2: One-Click Launch (Linux/Mac)**
```bash
# Run this command:
./start_smartstock.sh
```

### **🎯 Method 3: Step-by-Step (All Platforms)**
```bash
# Follow the detailed guide:
# Open: START_HERE.md
```

---

## ⚡ **Super Quick Start (2 minutes):**

```bash
# 1. Install packages
pip install -r requirements.txt

# 2. Train models & test
python test_complete_system.py

# 3. Start everything (run in separate terminals)
python smartstock_ai/api/main.py        # Terminal 1
python run_dashboard.py                 # Terminal 2
```

**Then open:** http://localhost:8501 (Dashboard) & http://localhost:8000 (API)

---

## 🔍 **Verify It's Working:**

### **✅ Quick Check:**
```bash
python quick_status_check.py
```

**Should show:**
```
🎉 System Status: FULLY OPERATIONAL
✅ All systems are ready for production!
```

### **✅ Dashboard Check:**
- Open: http://localhost:8501
- Should see: Green status indicators for API, Models, Anomaly Detection

### **✅ API Check:**
- Open: http://localhost:8000
- Should see: `{"status":"healthy","timestamp":"..."}`

---

## 🎯 **What You Get:**

### **📊 Web Dashboard** (http://localhost:8501)
- **System Overview**: Health monitoring
- **Model Performance**: Accuracy tracking  
- **FinOps Analytics**: Cost monitoring
- **API Testing**: Live forecast testing
- **Data Analytics**: Dataset insights

### **🌐 REST API** (http://localhost:8000)
- **Forecast Generation**: SKU demand predictions
- **Batch Processing**: Multiple forecasts
- **Stock Alerts**: Inventory warnings
- **Model Status**: Performance metrics
- **Health Monitoring**: System status

### **🤖 ML Models**
- **Gradient Boosting**: Short-term forecasting (1-7 days)
- **LSTM Networks**: Seasonal forecasting (30-365 days)
- **Anomaly Detection**: Stockout/surge alerts

### **💰 FinOps Monitoring**
- **Cost Tracking**: Training & inference costs
- **ROI Analysis**: Return on investment
- **Budget Alerts**: Spending thresholds
- **Auto-scaling**: Cost optimization

---

## 🔧 **Troubleshooting:**

### **Problem: Packages won't install**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### **Problem: API won't start**
```bash
# Check if port is busy
netstat -an | findstr :8000  # Windows
lsof -i :8000                # Linux/Mac

# Use different port if needed
```

### **Problem: Dashboard won't open**
```bash
# Manually open browser to:
http://localhost:8501
```

### **Problem: No forecasts generated**
```bash
# Retrain models
python test_complete_system.py

# Restart API
python smartstock_ai/api/main.py
```

---

## 📞 **Need Help?**

1. **Check system status:** `python quick_status_check.py`
2. **Run health check:** `python monitoring/health_check.py`  
3. **View detailed guide:** Open `START_HERE.md`
4. **Run full demo:** `python demo_complete_system.py`

---

## 🎉 **Success Indicators:**

You know it's working when:
- ✅ Quick status shows "FULLY OPERATIONAL"
- ✅ Dashboard loads with green indicators
- ✅ API responds at http://localhost:8000
- ✅ Forecasts generate successfully
- ✅ All health checks pass

**🚀 You're ready to use SmartStockAI for AI-powered logistics optimization!**