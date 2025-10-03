# 🚀 MLOps Phase 1: Model Registration & Foundation

**Goal:** Register models in Azure ML and set up foundational MLOps infrastructure  
**Time:** 4-6 hours  
**Status:** 🟡 In Progress

---

## **📋 What We'll Accomplish**

### **Phase 1 Tasks:**
1. ✅ Fix Azure ML Workspace storage configuration
2. ✅ Register all 3 models in Azure ML Registry
3. ✅ Set up model versioning
4. ✅ Add model metadata and tags
5. ✅ Create model deployment configuration
6. ✅ Set up basic monitoring

---

## **🔧 Step 1: Fix Azure ML Storage (Azure Portal)**

The model registration failed because the ML Workspace needs proper storage configuration.

### **Action Required (You need to do this in Azure Portal):**

1. **Go to Azure Portal:** https://portal.azure.com
2. **Navigate to ML Workspace:**
   - Search for "Machine Learning"
   - Click on `smartstock-ml-workspace`
3. **Check Storage Account:**
   - Click on "Properties" in left menu
   - Look for "Storage account" field
   - If empty or showing error, we need to fix it

### **Option A: Recreate ML Workspace with Storage**

If storage is not configured:

```powershell
# Delete and recreate ML Workspace with proper storage
az ml workspace delete --name smartstock-ml-workspace --resource-group smartstock-ai-rg --yes

# Create with explicit storage account
az ml workspace create \
  --name smartstock-ml-workspace \
  --resource-group smartstock-ai-rg \
  --location ukwest \
  --storage-account smartstockaistorage \
  --container-registry smartstockai \
  --key-vault smartstock-keyvault
```

### **Option B: Use Existing Storage**

If ML Workspace was created with auto-generated storage:

1. In Azure Portal → ML Workspace → Properties
2. Note the storage account name (usually starts with "smartstock")
3. We'll use that storage account

---

## **🔧 Step 2: Register Models (Automated)**

Once storage is fixed, run this script:

```powershell
# Set environment variables
$env:AZURE_SUBSCRIPTION_ID = "7f13a298-0439-457b-8578-04dbd8fee85b"
$env:AZURE_RESOURCE_GROUP = "smartstock-ai-rg"
$env:AZURE_ML_WORKSPACE = "smartstock-ml-workspace"

# Run model registration
python azure_model_registration.py
```

This will register:
- Gradient Boosting Model (short-term forecasting)
- LSTM Model (seasonal patterns)
- Anomaly Detection Model (stockout alerts)

---

## **🔧 Step 3: Verify Model Registration**

Check if models are registered:

```powershell
# List registered models
az ml model list \
  --workspace-name smartstock-ml-workspace \
  --resource-group smartstock-ai-rg \
  --output table

# Get details of a specific model
az ml model show \
  --name smartstock-gradient-boosting \
  --workspace-name smartstock-ml-workspace \
  --resource-group smartstock-ai-rg
```

---

## **🔧 Step 4: Set Up Model Versioning**

Models are automatically versioned. Each time you register, version increments.

To register a new version:

```python
from azureml.core import Workspace, Model

ws = Workspace.from_config()

# Register new version
model = Model.register(
    workspace=ws,
    model_path="models/sklearn_short_term_model.joblib",
    model_name="smartstock-gradient-boosting",
    tags={"version": "2.0", "accuracy": "0.87"},
    description="Updated model with improved accuracy"
)
```

---

## **🔧 Step 5: Add Model Metadata**

Enhance models with rich metadata:

```python
# Add tags and properties
model.add_tags({
    "framework": "scikit-learn",
    "algorithm": "gradient_boosting",
    "training_date": "2025-10-02",
    "accuracy": "0.85",
    "dataset_size": "1M_records"
})

model.add_properties({
    "mae": "12.34",
    "rmse": "18.67",
    "mape": "0.15"
})
```

---

## **🔧 Step 6: Create Model Deployment Config**

Prepare models for deployment:

```python
from azureml.core.model import InferenceConfig
from azureml.core.environment import Environment

# Create environment
env = Environment(name="smartstock-env")
env.python.conda_dependencies.add_pip_package("fastapi")
env.python.conda_dependencies.add_pip_package("scikit-learn")
env.python.conda_dependencies.add_pip_package("pandas")

# Create inference config
inference_config = InferenceConfig(
    entry_script="score.py",
    environment=env
)
```

---

## **📊 Phase 1 Success Criteria**

You'll know Phase 1 is complete when:

- ✅ Azure ML Workspace has storage configured
- ✅ All 3 models are registered in Azure ML
- ✅ Models have version numbers (v1)
- ✅ Models have metadata (accuracy, framework, etc.)
- ✅ You can list models via Azure CLI
- ✅ You can see models in Azure ML Studio UI

---

## **🧪 Testing Phase 1**

Run this to verify everything works:

```powershell
# Test script
.\check_mlops_status.ps1

# Should show:
# - ML Workspace: Connected
# - Registered Models: 3 found
# - Model versions: All v1
```

---

## **⚠️ Common Issues & Solutions**

### **Issue 1: Storage Account Not Found**
**Solution:** Recreate ML Workspace with explicit storage (see Step 1, Option A)

### **Issue 2: Authentication Failed**
**Solution:** 
```powershell
az login
az account set --subscription "7f13a298-0439-457b-8578-04dbd8fee85b"
```

### **Issue 3: Models Already Exist**
**Solution:** This is fine! It will create a new version (v2, v3, etc.)

### **Issue 4: Permission Denied**
**Solution:** Ensure you're Owner or Contributor on the resource group

---

## **📈 What's Next (Phase 2)**

After Phase 1 is complete, we'll move to:
- MLflow experiment tracking
- CI/CD pipeline setup
- Application Insights integration
- Automated testing

---

## **💡 Tips**

1. **Take your time** - Phase 1 is foundational
2. **Test each step** - Don't rush to the next
3. **Document issues** - Note any problems you encounter
4. **Ask questions** - If stuck, ask for help

---

## **🎯 Current Status**

- [x] Plan created
- [ ] Storage configured
- [ ] Models registered
- [ ] Metadata added
- [ ] Verification complete

**Let's start with Step 1: Fixing the storage configuration!**
