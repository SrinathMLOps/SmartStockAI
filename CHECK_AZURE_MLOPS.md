# How to Check MLOps in Azure Dashboard

## 🎯 Quick Overview

Here's how to verify your MLOps implementation in the Azure Portal.

## 📊 Step-by-Step Azure Dashboard Checks

### 1. Azure ML Workspace

**Navigate to:**
```
Azure Portal → Resource Groups → smartstock-ai-rg → smartstock-ml-workspace
```

**Check:**
- ✅ Workspace is created and active
- ✅ Compute instances are available
- ✅ Storage account is linked

**What to Look For:**
- Status: "Succeeded"
- Location: UK South or UK West
- Associated storage account

---

### 2. Registered Models

**Navigate to:**
```
Azure ML Workspace → Models
```

**Check:**
- ✅ Gradient Boosting model registered
- ✅ LSTM model registered
- ✅ Anomaly Detector model registered

**What to Look For:**
- Model names (e.g., "gradient_boosting_v1", "lstm_seasonal_v1")
- Version numbers
- Registration date
- Model metrics (accuracy, MAE, MAPE)

**How to Register Models:**
```bash
python azure_model_registration.py
```

---

### 3. Compute Resources

**Navigate to:**
```
Azure ML Workspace → Compute → Compute Instances
```

**Check:**
- ✅ Compute instances created
- ✅ Auto-scaling configured (0-3 nodes)
- ✅ Regions: UK South, UK West

**What to Look For:**
- Instance state (Running/Stopped)
- VM size (e.g., Standard_DS3_v2)
- Auto-shutdown configured

---

### 4. Datasets

**Navigate to:**
```
Azure ML Workspace → Data → Datasets
```

**Check:**
- ✅ Training datasets uploaded
- ✅ Validation datasets available
- ✅ Data versioning enabled

**What to Look For:**
- Dataset names
- Last modified date
- Size and row count

---

### 5. Experiments & Runs

**Navigate to:**
```
Azure ML Workspace → Experiments
```

**Check:**
- ✅ Training experiments logged
- ✅ Metrics tracked (accuracy, MAE, MAPE)
- ✅ Run history available

**What to Look For:**
- Experiment names
- Run status (Completed/Running/Failed)
- Metrics charts
- Training duration

---

### 6. Endpoints (Deployed Models)

**Navigate to:**
```
Azure ML Workspace → Endpoints → Real-time endpoints
```

**Check:**
- ✅ FastAPI endpoint deployed
- ✅ Endpoint is healthy
- ✅ Authentication configured

**What to Look For:**
- Endpoint URL
- Deployment state (Healthy/Unhealthy)
- Traffic allocation
- Request logs

---

### 7. Container Apps (API Service)

**Navigate to:**
```
Azure Portal → Resource Groups → smartstock-ai-rg → Container Apps
```

**Check:**
- ✅ smartstock-api container running
- ✅ Ingress enabled
- ✅ HTTPS configured

**What to Look For:**
- Application URL
- Replica count
- CPU/Memory usage
- Logs and metrics

**Test Endpoint:**
```bash
curl https://smartstock-api.azurecontainerapps.io/api/v1/health
```

---

### 8. Azure Pipelines (CI/CD)

**Navigate to:**
```
Azure DevOps → Pipelines
```

**Check:**
- ✅ Build pipeline configured
- ✅ Release pipeline configured
- ✅ Automated testing enabled

**What to Look For:**
- Pipeline runs
- Build status (Success/Failed)
- Deployment history
- Test results

---

### 9. Cost Management

**Navigate to:**
```
Azure Portal → Cost Management + Billing → Cost Analysis
```

**Check:**
- ✅ Training costs tracked
- ✅ Inference costs tracked
- ✅ Budget alerts configured

**What to Look For:**
- Daily/Monthly costs
- Cost by resource
- Budget vs actual spending
- Cost trends

**Filter by:**
- Resource group: smartstock-ai-rg
- Service: Machine Learning, Container Apps
- Time range: Last 30 days

---

### 10. Monitoring & Alerts

**Navigate to:**
```
Azure Portal → Monitor → Metrics
```

**Check:**
- ✅ Model performance metrics
- ✅ API latency metrics
- ✅ Error rate tracking

**What to Look For:**
- Request count
- Response time
- Error rate
- CPU/Memory usage

**Set Up Alerts:**
```
Monitor → Alerts → Create alert rule
```

Alert conditions:
- Model accuracy < 80%
- API error rate > 5%
- Cost exceeds budget

---

## 🔍 Quick Verification Checklist

### Azure ML Workspace:
- [ ] Workspace created
- [ ] Models registered
- [ ] Compute configured
- [ ] Datasets uploaded
- [ ] Experiments running

### Deployment:
- [ ] Container App running
- [ ] API endpoint accessible
- [ ] HTTPS enabled
- [ ] Authentication working

### Monitoring:
- [ ] Metrics being collected
- [ ] Alerts configured
- [ ] Costs tracked
- [ ] Logs available

### CI/CD:
- [ ] Pipelines configured
- [ ] Automated testing
- [ ] Deployment automation

---

## 🚀 Commands to Deploy to Azure

### 1. Register Models:
```bash
python azure_model_registration.py
```

### 2. Deploy Container App:
```bash
.\deploy_to_azure.ps1
```

### 3. Check Deployment Status:
```bash
az containerapp show --name smartstock-api --resource-group smartstock-ai-rg
```

### 4. View Logs:
```bash
az containerapp logs show --name smartstock-api --resource-group smartstock-ai-rg --follow
```

### 5. Test API:
```bash
curl https://smartstock-api.azurecontainerapps.io/api/v1/health
```

---

## 📊 Azure Dashboard URLs

### Quick Links:
```
Azure Portal: https://portal.azure.com
Azure ML Studio: https://ml.azure.com
Azure DevOps: https://dev.azure.com
Cost Management: https://portal.azure.com/#blade/Microsoft_Azure_CostManagement/Menu/overview
```

### Direct Links (Replace with your subscription):
```
Resource Group:
https://portal.azure.com/#@YOUR_TENANT/resource/subscriptions/YOUR_SUBSCRIPTION/resourceGroups/smartstock-ai-rg

ML Workspace:
https://ml.azure.com/workspaces/smartstock-ml-workspace

Container Apps:
https://portal.azure.com/#@YOUR_TENANT/resource/subscriptions/YOUR_SUBSCRIPTION/resourceGroups/smartstock-ai-rg/providers/Microsoft.App/containerApps/smartstock-api
```

---

## 🎯 What Success Looks Like

### In Azure ML Workspace:
- ✅ 3 models registered (GB, LSTM, Anomaly)
- ✅ Experiments with metrics logged
- ✅ Compute instances available
- ✅ Datasets uploaded and versioned

### In Container Apps:
- ✅ API running and healthy
- ✅ Ingress enabled with HTTPS
- ✅ Logs showing successful requests
- ✅ Metrics showing low latency

### In Cost Management:
- ✅ Costs within budget
- ✅ Training costs tracked
- ✅ Inference costs tracked
- ✅ Alerts configured

### In Monitor:
- ✅ Metrics being collected
- ✅ No critical alerts
- ✅ Performance within SLA
- ✅ Error rate < 1%

---

## 🔧 Troubleshooting

### If Models Not Showing:
```bash
# Re-register models
python azure_model_registration.py

# Check registration status
az ml model list --workspace-name smartstock-ml-workspace --resource-group smartstock-ai-rg
```

### If Container App Not Running:
```bash
# Check status
az containerapp show --name smartstock-api --resource-group smartstock-ai-rg

# Restart app
az containerapp restart --name smartstock-api --resource-group smartstock-ai-rg

# View logs
az containerapp logs show --name smartstock-api --resource-group smartstock-ai-rg --follow
```

### If Costs Too High:
```bash
# Check current costs
az consumption usage list --start-date 2025-10-01 --end-date 2025-10-03

# Scale down compute
az ml compute update --name cpu-cluster --workspace-name smartstock-ml-workspace --resource-group smartstock-ai-rg --min-instances 0 --max-instances 1
```

---

## 📝 Summary

To check MLOps in Azure Dashboard:

1. **Azure ML Workspace** → Verify models, experiments, compute
2. **Container Apps** → Check API deployment and health
3. **Cost Management** → Monitor spending and budgets
4. **Azure Monitor** → View metrics and alerts
5. **Azure Pipelines** → Check CI/CD status

**All components should show "Healthy" or "Succeeded" status!** ✅

---

**Need Help?** Check these docs:
- `AZURE_MLOPS_DEPLOYMENT.md` - Full deployment guide
- `MLOPS_PHASE1_GUIDE.md` - Phase 1 setup
- `AZURE_DEPLOYMENT_SUCCESS.md` - Deployment verification
