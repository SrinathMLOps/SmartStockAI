# 📸 Azure Screenshots Guide - Mapped to 10 Project Steps

## 🎯 Purpose
This guide maps each of your 10 project achievements to specific Azure portal screenshots you should capture for LinkedIn.

---

## **STEP 1: Data Pipeline & Feature Engineering**

### Screenshot 1A: Azure Storage Account - Data Assets
**URL**: `https://portal.azure.com/#@/resource/subscriptions/{sub-id}/resourceGroups/smartstock-ai-rg/providers/Microsoft.Storage/storageAccounts/smartstockaistorage`

**What to Capture**:
- Storage account overview
- Containers showing:
  - `raw-data` (1M+ records)
  - `processed-features` (50+ features)
  - `model-artifacts`
- Storage metrics showing data volume

**LinkedIn Caption**:
"1M+ historical demand records processed through automated feature engineering pipeline, generating 50+ predictive features including seasonal patterns, lag features, and UK-specific holiday indicators"

**Key Metrics to Highlight**:
- ✅ 1M+ records
- ✅ 50+ features
- ✅ 2,160 unique SKUs
- ✅ 6 years of data (2011-2017)

---

### Screenshot 1B: Azure ML - Datasets
**URL**: `https://ml.azure.com/data`

**What to Capture**:
- Registered datasets in Azure ML
- Dataset versions
- Data profile showing:
  - Row count
  - Column count
  - Data quality metrics

**LinkedIn Caption**:
"Enterprise data pipeline with automated validation, quality checks, and feature engineering transforming raw sales data into ML-ready datasets"

---

## **STEP 2: Machine Learning Models (3 Models)**

### Screenshot 2A: Azure ML - Model Registry
**URL**: `https://ml.azure.com/models`

**What to Capture**:
- All 3 models registered:
  - `gradient_boosting_forecaster`
  - `lstm_forecaster`
  - `anomaly_detector`
- Model versions
- Stage: Production
- Performance metrics (MAE, MAPE)

**LinkedIn Caption**:
"3 production ML models achieving 85%+ forecast accuracy: Gradient Boosting for short-term predictions, LSTM for seasonal trends, and Isolation Forest for anomaly detection"

**Key Metrics to Highlight**:
- ✅ 3 models in Production
- ✅ 85%+ accuracy
- ✅ MAE: 5-10 units
- ✅ MAPE: 3-5%

---

### Screenshot 2B: Azure ML - Model Details
**URL**: `https://ml.azure.com/models/{model-name}/version/{version}`

**What to Capture**:
- Individual model page showing:
  - Model type and algorithm
  - Training metrics
  - Model artifacts
  - Deployment status
  - Performance charts

**LinkedIn Caption**:
"Gradient Boosting model reducing stockouts by 40% and overstock by 30%, delivering £50K-100K in annual inventory cost savings"

---

## **STEP 3: MLOps & Experiment Tracking**

### Screenshot 3A: Azure ML - Experiments Overview
**URL**: `https://ml.azure.com/experiments`

**What to Capture**:
- List of experiments:
  - smartstock-gradient-boosting
  - smartstock-lstm-forecasting
  - smartstock-anomaly-detection
  - smartstock-production
- Number of runs per experiment
- Status (Completed)

**LinkedIn Caption**:
"MLOps pipeline with automated experiment tracking, comparing 8+ training runs to optimize hyperparameters and achieve best-in-class forecast accuracy"

**Key Metrics**:
- ✅ 8 experiments tracked
- ✅ 3 models registered
- ✅ Automated versioning
- ✅ Full audit trail

---

### Screenshot 3B: Azure ML - Experiment Comparison
**URL**: `https://ml.azure.com/experiments/{experiment-name}`

**What to Capture**:
- Multiple runs side-by-side
- Metrics comparison table (MAE, MAPE, RMSE)
- Hyperparameter values
- Best run highlighted
- Performance charts

**LinkedIn Caption**:
"Data-driven model optimization with automated hyperparameter tuning, comparing metrics across multiple runs to select the best performing model"

---

### Screenshot 3C: Azure ML - Run Details
**URL**: `https://ml.azure.com/runs/{run-id}`

**What to Capture**:
- Individual run page showing:
  - Parameters logged
  - Metrics tracked
  - Artifacts stored
  - Training duration
  - Compute used

**LinkedIn Caption**:
"Comprehensive experiment tracking capturing every training run with full reproducibility - parameters, metrics, artifacts, and model lineage"

---

## **STEP 4: Automated Retraining & Monitoring**

### Screenshot 4A: Azure ML - Compute Instances
**URL**: `https://ml.azure.com/compute/instances`

**What to Capture**:
- Compute instances for training
- Auto-scaling configuration
- Instance types (CPU/GPU)
- Status (Running/Stopped)
- Cost per hour

**LinkedIn Caption**:
"Automated retraining pipeline with cost-aware scaling, triggering model updates within 24 hours when accuracy drops below 80%"

**Key Metrics**:
- ✅ Auto-scaling enabled
- ✅ Drift detection active
- ✅ 80% manual work reduction
- ✅ ROI-based retraining

---

### Screenshot 4B: Azure Monitor - Alerts
**URL**: `https://portal.azure.com/#blade/Microsoft_Azure_Monitoring/AzureMonitoringBrowseBlade/alertsV2`

**What to Capture**:
- Alert rules configured:
  - Model accuracy < 80%
  - Data drift detected
  - Training job failed
- Alert history
- Notification channels

**LinkedIn Caption**:
"Proactive monitoring with automated alerts for model drift and accuracy degradation, ensuring models stay accurate without manual intervention"

---

## **STEP 5: FastAPI Service (REST API)**

### Screenshot 5A: Azure Container Apps - Overview
**URL**: `https://portal.azure.com/#@/resource/subscriptions/{sub-id}/resourceGroups/smartstock-ai-rg/providers/Microsoft.App/containerApps/smartstock-api`

**What to Capture**:
- Container app status (Running)
- Application URL (HTTPS endpoint)
- Replica count (1-10)
- Ingress configuration
- Environment variables

**LinkedIn Caption**:
"Production FastAPI service deployed on Azure Container Apps, serving 1000+ predictions/second with 99.9% uptime and sub-200ms response times"

**Key Metrics**:
- ✅ 99.9% uptime
- ✅ 1000+ req/sec
- ✅ < 200ms response
- ✅ Auto-scaling 1-10 replicas

---

### Screenshot 5B: Azure Container Apps - Metrics
**URL**: `https://portal.azure.com/#@/resource/.../containerApps/smartstock-api/metrics`

**What to Capture**:
- Request count over time
- Response time percentiles
- CPU/Memory usage
- Replica scaling events
- Success rate (99%+)

**LinkedIn Caption**:
"Real-time API performance monitoring showing consistent sub-200ms response times and 99%+ success rate handling thousands of inventory predictions daily"

---

### Screenshot 5C: Azure Container Apps - Logs
**URL**: `https://portal.azure.com/#@/resource/.../containerApps/smartstock-api/logs`

**What to Capture**:
- Live log stream
- API requests being processed
- Prediction responses
- Health check logs
- Error handling

**LinkedIn Caption**:
"Production API with comprehensive logging and error handling, providing full observability for debugging and performance optimization"

---

## **STEP 6: Replenishment & Alert System**

### Screenshot 6A: Application Insights - Live Metrics
**URL**: `https://portal.azure.com/#@/resource/.../providers/microsoft.insights/components/smartstock-insights/quickPulse`

**What to Capture**:
- Live metrics stream
- Incoming requests
- Alert generation events
- Response times
- Server health

**LinkedIn Caption**:
"Real-time alert system detecting stockout risks within 5 minutes, generating urgent reorder recommendations with confidence scoring"

**Key Metrics**:
- ✅ < 5 min alert response
- ✅ 3 alert types (stockout, surge, overstock)
- ✅ Confidence scoring
- ✅ 20+ hrs/week saved

---

### Screenshot 6B: Application Insights - Custom Events
**URL**: `https://portal.azure.com/#@/resource/.../providers/microsoft.insights/components/smartstock-insights/events`

**What to Capture**:
- Custom events logged:
  - StockoutAlertGenerated
  - SurgeAlertGenerated
  - ReorderRecommendation
- Event frequency
- Event properties
- Timeline view

**LinkedIn Caption**:
"Automated replenishment engine analyzing 2,160 SKUs across 4 warehouses, generating actionable reorder recommendations with estimated cost impact"

---

## **STEP 7: FinOps & Cost Management**

### Screenshot 7A: Azure Cost Management - Overview
**URL**: `https://portal.azure.com/#blade/Microsoft_Azure_CostManagement/Menu/overview`

**What to Capture**:
- Current month costs (£500-1000)
- Cost breakdown by service:
  - Azure ML Workspace
  - Container Apps
  - Storage
  - Compute
- Cost trends over time
- Budget status

**LinkedIn Caption**:
"Achieving 5-10x ROI with £50K-100K annual savings while maintaining cloud infrastructure costs under £1000/month"

**Key Financial Metrics**:
- ✅ Monthly cost: £500-1000
- ✅ Annual savings: £50K-100K
- ✅ ROI: 5-10x
- ✅ Net benefit: £40K-90K/year

---

### Screenshot 7B: Azure Cost Management - Cost Analysis
**URL**: `https://portal.azure.com/#blade/Microsoft_Azure_CostManagement/Menu/costanalysis`

**What to Capture**:
- Detailed cost breakdown
- Cost by resource
- Cost by service
- Daily cost trends
- Forecast for month

**LinkedIn Caption**:
"Cost-aware MLOps with real-time tracking of training, inference, and storage costs, ensuring optimal ROI for every model deployment"

---

### Screenshot 7C: Azure Cost Management - Budgets
**URL**: `https://portal.azure.com/#blade/Microsoft_Azure_CostManagement/Menu/budgets`

**What to Capture**:
- Budget configured (e.g., £1000/month)
- Alert thresholds (80%, 90%, 100%)
- Current spend vs. budget
- Budget forecast
- Alert history

**LinkedIn Caption**:
"Proactive cost management with automated budget alerts ensuring cloud costs stay predictable while maximizing business value"

---

## **STEP 8: Streamlit Dashboard**

### Screenshot 8A: Container Apps - Dashboard Service
**URL**: `https://portal.azure.com/#@/resource/.../containerApps/smartstock-dashboard`

**What to Capture**:
- Dashboard container app running
- Application URL
- Replica configuration
- Health status
- Access logs

**LinkedIn Caption**:
"Interactive Streamlit dashboard providing real-time insights to non-technical users, saving 10+ hours/week of manual report generation"

**Key Features**:
- ✅ 6 dashboard pages
- ✅ Real-time updates
- ✅ Interactive charts
- ✅ Mobile responsive

---

### Screenshot 8B: Application Insights - Dashboard Usage
**URL**: `https://portal.azure.com/#@/resource/.../providers/microsoft.insights/components/smartstock-insights/usage`

**What to Capture**:
- User sessions
- Page views by dashboard page
- User engagement metrics
- Session duration
- Popular features

**LinkedIn Caption**:
"Self-service analytics dashboard empowering business users to access inventory insights, forecast accuracy, and cost metrics without technical expertise"

---

## **STEP 9: Azure Cloud Deployment**

### Screenshot 9A: Resource Group - Complete Infrastructure
**URL**: `https://portal.azure.com/#@/resource/subscriptions/{sub-id}/resourceGroups/smartstock-ai-rg/overview`

**What to Capture**:
- All resources in one view:
  - Azure ML Workspace
  - Container Apps (API + Dashboard)
  - Storage Account
  - Container Registry
  - Key Vault
  - Application Insights
  - Log Analytics Workspace
- Resource health status (all green)
- Location (UK West/South)

**LinkedIn Caption**:
"Complete MLOps infrastructure on Azure with 8 integrated services supporting enterprise-scale inventory optimization across multiple UK regions"

**Key Infrastructure**:
- ✅ 8 Azure services
- ✅ Multi-region setup
- ✅ 99.9% uptime SLA
- ✅ Auto-scaling enabled

---

### Screenshot 9B: Azure Container Registry
**URL**: `https://portal.azure.com/#@/resource/.../providers/Microsoft.ContainerRegistry/registries/smartstockai`

**What to Capture**:
- Container images stored:
  - smartstock-api:latest
  - smartstock-dashboard:latest
- Image tags and versions
- Repository list
- Webhook configurations

**LinkedIn Caption**:
"Containerized deployment with Docker images stored in Azure Container Registry, enabling zero-downtime blue-green deployments"

---

### Screenshot 9C: Azure Key Vault
**URL**: `https://portal.azure.com/#@/resource/.../providers/Microsoft.KeyVault/vaults/smartstock-keyvault`

**What to Capture**:
- Secrets stored (count, not values!)
- Access policies configured
- Audit logs enabled
- Compliance status

**LinkedIn Caption**:
"Enterprise-grade security with Azure Key Vault managing API keys, connection strings, and credentials with full audit trail for compliance"

---

### Screenshot 9D: Azure ML Workspace - Overview
**URL**: `https://ml.azure.com/home`

**What to Capture**:
- Workspace dashboard showing:
  - Models: 3 registered
  - Experiments: 8 tracked
  - Compute: Active instances
  - Datasets: Registered
  - Endpoints: Deployed
- Recent activity
- Quick links

**LinkedIn Caption**:
"Azure Machine Learning workspace orchestrating the complete MLOps lifecycle from data preparation to model deployment and monitoring"

---

## **STEP 10: Testing, Documentation & Verification**

### Screenshot 10A: Azure DevOps - CI/CD Pipeline
**URL**: `https://dev.azure.com/{org}/{project}/_build`

**What to Capture**:
- Pipeline runs (azure-pipelines.yml)
- Build history (all successful)
- Test results (23/23 passing)
- Deployment stages
- Code coverage (85%+)

**LinkedIn Caption**:
"Automated CI/CD pipeline with 23 unit tests ensuring code quality, with 85%+ test coverage and automated deployment to Azure"

**Key Quality Metrics**:
- ✅ 23/23 tests passing
- ✅ 85%+ coverage
- ✅ Automated deployment
- ✅ 15+ documentation guides

---

### Screenshot 10B: Azure Monitor - Application Map
**URL**: `https://portal.azure.com/#@/resource/.../providers/microsoft.insights/components/smartstock-insights/applicationMap`

**What to Capture**:
- Application topology showing:
  - API service
  - Dashboard service
  - Azure ML endpoints
  - Storage dependencies
- Health status of each component
- Request flow between services

**LinkedIn Caption**:
"Complete system architecture with full observability, showing real-time health and dependencies across all microservices"

---

### Screenshot 10C: Azure Monitor - Workbooks
**URL**: `https://portal.azure.com/#@/resource/.../providers/microsoft.insights/components/smartstock-insights/workbooks`

**What to Capture**:
- Custom workbooks created:
  - System Health Dashboard
  - Performance Metrics
  - Cost Analysis
  - Model Performance
- Interactive charts and tables
- KPI summaries

**LinkedIn Caption**:
"Production-ready monitoring with custom Azure workbooks providing comprehensive visibility into system health, performance, and business metrics"

---

## 📋 **SCREENSHOT CHECKLIST**

### Before Taking Screenshots:

1. **Deploy to Azure**:
```powershell
.\deploy_to_azure.ps1
```

2. **Register Models**:
```powershell
python azure_model_registration.py
```

3. **Verify All Services Running**:
- Check Resource Group (all resources healthy)
- Check Container Apps (API + Dashboard running)
- Check Azure ML (models registered)

4. **Generate Some Activity**:
- Make API calls to generate metrics
- Access dashboard to generate usage data
- Trigger some alerts

### Screenshot Quality Standards:
- ✅ Resolution: 1920x1080 minimum
- ✅ Browser: Clean (no bookmarks, extensions visible)
- ✅ Zoom: 100% (or 90% for full page views)
- ✅ Redact: Subscription IDs, tenant IDs, personal info
- ✅ Highlight: Use arrows/boxes for key metrics
- ✅ Theme: Use Azure portal light theme for consistency

### What to Redact:
- ❌ Subscription IDs
- ❌ Tenant IDs
- ❌ Email addresses
- ❌ API keys/secrets (if visible)
- ❌ Personal information
- ✅ Keep: Resource names, metrics, costs, performance data

---

## 🎯 **LINKEDIN POST STRUCTURE (10 Slides)**

### Slide 1: Hook
"Built an AI system that saves £50K-100K annually 🚀"
**Screenshot**: Resource Group Overview (Step 9A)

### Slide 2: Data Pipeline
"1M+ records → 50+ ML features"
**Screenshot**: Azure Storage / ML Datasets (Step 1A/1B)

### Slide 3: ML Models
"3 production models, 85%+ accuracy"
**Screenshot**: Model Registry (Step 2A)

### Slide 4: MLOps
"8 experiments tracked, automated optimization"
**Screenshot**: Experiments Comparison (Step 3B)

### Slide 5: API Service
"1000+ predictions/sec, 99.9% uptime"
**Screenshot**: Container Apps Metrics (Step 5B)

### Slide 6: Alerts
"5-minute stockout detection"
**Screenshot**: Application Insights Live Metrics (Step 6A)

### Slide 7: FinOps
"£50K-100K savings, 5-10x ROI"
**Screenshot**: Cost Management (Step 7A)

### Slide 8: Dashboard
"Self-service analytics for business users"
**Screenshot**: Dashboard Usage (Step 8B)

### Slide 9: Infrastructure
"Complete Azure MLOps stack"
**Screenshot**: Application Map (Step 10B)

### Slide 10: Results
"Production-ready, enterprise-scale"
**Screenshot**: Azure ML Workspace Overview (Step 9D)

---

## 🎨 **VISUAL TIPS**

### Use Annotations:
- Add arrows pointing to key metrics
- Circle important numbers (£50K savings, 85% accuracy)
- Add text boxes with "Before → After" comparisons
- Highlight green checkmarks for healthy status

### Color Coding:
- 🟢 Green: Success metrics, healthy status
- 🔵 Blue: Performance metrics, costs
- 🟡 Yellow: Warnings, attention needed
- 🔴 Red: Critical alerts (for demo purposes)

### Storytelling:
- Start with business problem (stockouts cost money)
- Show technical solution (Azure MLOps)
- Prove results (metrics, costs, ROI)
- End with call to action (connect with me)

---

## 📱 **BONUS: Mobile Screenshots**

If you have a mobile-responsive dashboard:
- Take screenshots on tablet/phone
- Show accessibility for field workers
- Demonstrate real-time alerts on mobile

---

## 🚀 **READY TO CAPTURE?**

Follow this guide step-by-step to capture all 20+ screenshots needed to showcase your complete SmartStockAI project on LinkedIn!

**Remember**: Focus on business value, not just technical features. Show how Azure MLOps solves real inventory problems and delivers measurable ROI!
