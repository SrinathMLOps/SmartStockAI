# 🚀 Deploy SmartStockAI to Azure - Quick Start

## ✅ Pre-Deployment Checklist

- [x] Docker installed (v28.1.1)
- [x] Models trained (6 models ready)
- [x] Azure deployment scripts ready
- [ ] Azure CLI installed
- [ ] Azure account with active subscription

## 🎯 Deployment Options

### Option 1: Automated PowerShell Deployment (Recommended)

This will create all Azure resources and deploy your application automatically.

```powershell
# Run the automated deployment script
.\deploy_to_azure.ps1
```

**What it does:**
1. Creates Resource Group
2. Creates Container Registry
3. Creates ML Workspace
4. Creates Storage Account
5. Creates Key Vault
6. Builds Docker image
7. Pushes to Azure Container Registry
8. Creates Container Apps environment
9. Deploys your application
10. Provides you with the live URL

**Time:** ~15-20 minutes

---

### Option 2: Manual Azure Portal Deployment

Follow the comprehensive guide in `AZURE_UI_DEPLOYMENT_GUIDE.md` for step-by-step instructions using only the Azure Portal UI.

**Time:** ~30-40 minutes

---

### Option 3: Step-by-Step CLI Deployment

If you want more control, run commands individually:

#### Step 1: Install Azure CLI (if not installed)

Download from: <https://aka.ms/installazurecliwindows>

Or use winget:
```powershell
winget install -e --id Microsoft.AzureCLI
```

#### Step 2: Login to Azure

```powershell
az login
```

#### Step 3: Set your subscription (if you have multiple)

```powershell
# List subscriptions
az account list --output table

# Set active subscription
az account set --subscription "YOUR_SUBSCRIPTION_ID"
```

#### Step 4: Create Resource Group

```powershell
az group create `
    --name smartstock-ai-rg `
    --location uksouth
```

#### Step 5: Create Container Registry

```powershell
az acr create `
    --name smartstockai `
    --resource-group smartstock-ai-rg `
    --sku Standard `
    --admin-enabled true
```

#### Step 6: Build and Push Docker Image

```powershell
# Build the image
docker build -f Dockerfile.azure -t smartstock-ai:latest .

# Login to ACR
az acr login --name smartstockai

# Tag and push
docker tag smartstock-ai:latest smartstockai.azurecr.io/smartstock-ai:latest
docker push smartstockai.azurecr.io/smartstock-ai:latest
```

#### Step 7: Create Container Apps Environment

```powershell
az containerapp env create `
    --name smartstock-env `
    --resource-group smartstock-ai-rg `
    --location uksouth
```

#### Step 8: Deploy Container App

```powershell
az containerapp create `
    --name smartstock-ai-app `
    --resource-group smartstock-ai-rg `
    --environment smartstock-env `
    --image smartstockai.azurecr.io/smartstock-ai:latest `
    --target-port 8000 `
    --ingress external `
    --min-replicas 1 `
    --max-replicas 10 `
    --cpu 1.0 `
    --memory 2Gi
```

#### Step 9: Get Your Application URL

```powershell
az containerapp show `
    --name smartstock-ai-app `
    --resource-group smartstock-ai-rg `
    --query "properties.configuration.ingress.fqdn" `
    --output tsv
```

---

## 🧪 Test Your Deployment

Once deployed, test these endpoints:

```powershell
# Replace YOUR_APP_URL with your actual URL
$APP_URL = "your-app-url.azurecontainerapps.io"

# Health check
curl "https://$APP_URL/health"

# Model status
curl "https://$APP_URL/api/v1/model/status"

# API documentation
Start-Process "https://$APP_URL/docs"
```

---

## 📊 Register Models in Azure ML (Optional)

After deployment, register your models in Azure ML:

```powershell
# Set environment variables
$env:AZURE_SUBSCRIPTION_ID = "your-subscription-id"
$env:AZURE_RESOURCE_GROUP = "smartstock-ai-rg"
$env:AZURE_ML_WORKSPACE = "smartstock-ml-workspace"

# Register models
python azure_model_registration.py
```

---

## 💰 Cost Estimation

**Monthly costs (approximate):**
- Container Apps: £20-50 (depending on usage)
- Container Registry: £4
- ML Workspace: £0 (pay per use)
- Storage Account: £1-5
- Key Vault: £0.03

**Total: ~£25-60/month**

---

## 🔧 Troubleshooting

### Azure CLI not found
```powershell
winget install -e --id Microsoft.AzureCLI
```

### Docker not running
```powershell
# Start Docker Desktop
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```

### Container Registry login fails
```powershell
# Get admin credentials
az acr credential show --name smartstockai --resource-group smartstock-ai-rg
```

### Deployment fails
```powershell
# Check logs
az containerapp logs show `
    --name smartstock-ai-app `
    --resource-group smartstock-ai-rg `
    --follow
```

---

## 🎯 Quick Commands Reference

```powershell
# Check deployment status
az containerapp show --name smartstock-ai-app --resource-group smartstock-ai-rg

# View logs
az containerapp logs show --name smartstock-ai-app --resource-group smartstock-ai-rg --follow

# Scale app
az containerapp update --name smartstock-ai-app --resource-group smartstock-ai-rg --min-replicas 2 --max-replicas 20

# Delete everything (cleanup)
az group delete --name smartstock-ai-rg --yes --no-wait
```

---

## 🚀 Ready to Deploy?

Choose your deployment method and run the commands above!

**Recommended:** Start with Option 1 (Automated PowerShell Deployment) for the fastest deployment.

```powershell
.\deploy_to_azure.ps1
```

Good luck! 🎉
