# SmartStockAI Azure Deployment Script (PowerShell)
# This script deploys SmartStockAI to Azure using MLOps best practices

# Configuration
$RESOURCE_GROUP = "smartstock-ai-rg"
$LOCATION = "ukwest"
$ACR_NAME = "smartstockai"
$APP_NAME = "smartstock-ai-app"
$WORKSPACE_NAME = "smartstock-ml-workspace"
$STORAGE_NAME = "smartstockaistorage"
$KEYVAULT_NAME = "smartstock-keyvault"

Write-Host "SmartStockAI Azure Deployment" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan

# Check if Azure CLI is installed
try {
    az --version | Out-Null
    Write-Host "[OK] Azure CLI ready" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Azure CLI is not installed. Please install it first." -ForegroundColor Red
    Write-Host "Download from: https://aka.ms/installazurecliwindows" -ForegroundColor Yellow
    exit 1
}

# Check if logged in to Azure
try {
    az account show | Out-Null
} catch {
    Write-Host "Please login to Azure first:" -ForegroundColor Yellow
    az login
}

# Step 1: Create or Use Existing Resource Group
Write-Host "`nChecking resource group..." -ForegroundColor Cyan
$rgExists = az group exists --name $RESOURCE_GROUP
if ($rgExists -eq "true") {
    Write-Host "[OK] Resource group already exists" -ForegroundColor Green
} else {
    Write-Host "Creating resource group..." -ForegroundColor Cyan
    az group create `
        --name $RESOURCE_GROUP `
        --location $LOCATION `
        --output table
}

# Step 2: Create Azure Container Registry
Write-Host "`nCreating Azure Container Registry..." -ForegroundColor Cyan
az acr create `
    --name $ACR_NAME `
    --resource-group $RESOURCE_GROUP `
    --sku Standard `
    --admin-enabled true `
    --output table

# Step 3: Create Azure ML Workspace
Write-Host "`nCreating Azure ML Workspace..." -ForegroundColor Cyan
az ml workspace create `
    --name $WORKSPACE_NAME `
    --resource-group $RESOURCE_GROUP `
    --location $LOCATION `
    --output table

# Step 4: Create Storage Account
Write-Host "`nCreating storage account..." -ForegroundColor Cyan
az storage account create `
    --name $STORAGE_NAME `
    --resource-group $RESOURCE_GROUP `
    --location $LOCATION `
    --sku Standard_LRS `
    --output table

# Step 5: Create Key Vault
Write-Host "`nCreating Key Vault..." -ForegroundColor Cyan
az keyvault create `
    --name $KEYVAULT_NAME `
    --resource-group $RESOURCE_GROUP `
    --location $LOCATION `
    --output table

# Step 6: Build and Push Docker Image
Write-Host "`nBuilding Docker image..." -ForegroundColor Cyan
docker build -f Dockerfile.azure -t smartstock-ai:latest .

Write-Host "`nPushing to Azure Container Registry..." -ForegroundColor Cyan
az acr login --name $ACR_NAME
docker tag smartstock-ai:latest "$ACR_NAME.azurecr.io/smartstock-ai:latest"
docker push "$ACR_NAME.azurecr.io/smartstock-ai:latest"

# Step 7: Create Container Apps Environment
Write-Host "`nCreating Container Apps environment..." -ForegroundColor Cyan
az containerapp env create `
    --name "smartstock-env" `
    --resource-group $RESOURCE_GROUP `
    --location $LOCATION `
    --output table

# Step 8: Deploy Container App
Write-Host "`nDeploying Container App..." -ForegroundColor Cyan
az containerapp create `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --environment "smartstock-env" `
    --image "$ACR_NAME.azurecr.io/smartstock-ai:latest" `
    --target-port 8000 `
    --ingress external `
    --min-replicas 1 `
    --max-replicas 10 `
    --cpu 1.0 `
    --memory 2Gi `
    --output table

# Step 9: Get Container App URL
Write-Host "`nGetting application URL..." -ForegroundColor Cyan
$APP_URL = az containerapp show `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --query "properties.configuration.ingress.fqdn" `
    --output tsv

Write-Host "`n=== Deployment Complete ===" -ForegroundColor Green
Write-Host "=======================" -ForegroundColor Green
Write-Host "Application URL: https://$APP_URL" -ForegroundColor Yellow
Write-Host "Health Check: https://$APP_URL/health" -ForegroundColor Yellow
Write-Host "API Docs: https://$APP_URL/docs" -ForegroundColor Yellow
Write-Host "Model Status: https://$APP_URL/api/v1/model/status" -ForegroundColor Yellow

Write-Host "`nAzure Resources Created:" -ForegroundColor Cyan
Write-Host "   - Resource Group: $RESOURCE_GROUP"
Write-Host "   - Container Registry: $ACR_NAME"
Write-Host "   - ML Workspace: $WORKSPACE_NAME"
Write-Host "   - Container App: $APP_NAME"
Write-Host "   - Storage Account: $STORAGE_NAME"
Write-Host "   - Key Vault: $KEYVAULT_NAME"

Write-Host "`nNext Steps:" -ForegroundColor Cyan
Write-Host "1. Register models: python azure_model_registration.py"
Write-Host "2. Set up monitoring and alerts"
Write-Host "3. Configure CI/CD pipeline"
Write-Host "4. Test the deployed endpoints"

Write-Host "`nTest your deployment:" -ForegroundColor Cyan
Write-Host "curl https://$APP_URL/health"
Write-Host "curl https://$APP_URL/api/v1/model/status"
