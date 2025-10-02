#!/bin/bash

# SmartStockAI Azure Deployment Script
# This script deploys SmartStockAI to Azure using MLOps best practices

set -e  # Exit on any error

# Configuration
RESOURCE_GROUP="smartstock-ai-rg"
LOCATION="uksouth"
ACR_NAME="smartstockai"
APP_NAME="smartstock-ai-app"
WORKSPACE_NAME="smartstock-ml-workspace"
STORAGE_NAME="smartstockaistorage"
KEYVAULT_NAME="smartstock-keyvault"

echo "🚀 SmartStockAI Azure Deployment"
echo "=================================="

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo "❌ Azure CLI is not installed. Please install it first."
    exit 1
fi

# Check if logged in to Azure
if ! az account show &> /dev/null; then
    echo "🔐 Please login to Azure first:"
    az login
fi

echo "✅ Azure CLI ready"

# Step 1: Create Resource Group
echo "📦 Creating resource group..."
az group create \
    --name $RESOURCE_GROUP \
    --location $LOCATION \
    --output table

# Step 2: Create Azure Container Registry
echo "🐳 Creating Azure Container Registry..."
az acr create \
    --name $ACR_NAME \
    --resource-group $RESOURCE_GROUP \
    --sku Standard \
    --admin-enabled true \
    --output table

# Step 3: Create Azure ML Workspace
echo "🤖 Creating Azure ML Workspace..."
az ml workspace create \
    --name $WORKSPACE_NAME \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --output table

# Step 4: Create Storage Account
echo "💾 Creating storage account..."
az storage account create \
    --name $STORAGE_NAME \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --sku Standard_LRS \
    --output table

# Step 5: Create Key Vault
echo "🔐 Creating Key Vault..."
az keyvault create \
    --name $KEYVAULT_NAME \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --output table

# Step 6: Build and Push Docker Image
echo "🔨 Building Docker image..."
docker build -f Dockerfile.azure -t smartstock-ai:latest .

echo "📤 Pushing to Azure Container Registry..."
az acr login --name $ACR_NAME
docker tag smartstock-ai:latest $ACR_NAME.azurecr.io/smartstock-ai:latest
docker push $ACR_NAME.azurecr.io/smartstock-ai:latest

# Step 7: Create Container Apps Environment
echo "🌐 Creating Container Apps environment..."
az containerapp env create \
    --name "smartstock-env" \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --output table

# Step 8: Deploy Container App
echo "🚀 Deploying Container App..."
az containerapp create \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --environment "smartstock-env" \
    --image "$ACR_NAME.azurecr.io/smartstock-ai:latest" \
    --target-port 8003 \
    --ingress external \
    --min-replicas 1 \
    --max-replicas 10 \
    --cpu 1.0 \
    --memory 2Gi \
    --output table

# Step 9: Get Container App URL
echo "🌐 Getting application URL..."
APP_URL=$(az containerapp show \
    --name $APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query "properties.configuration.ingress.fqdn" \
    --output tsv)

echo ""
echo "🎉 Deployment Complete!"
echo "======================="
echo "📊 Application URL: https://$APP_URL"
echo "🏥 Health Check: https://$APP_URL/health"
echo "📖 API Docs: https://$APP_URL/docs"
echo "🔍 Model Status: https://$APP_URL/api/v1/model/status"
echo ""
echo "🔧 Azure Resources Created:"
echo "   - Resource Group: $RESOURCE_GROUP"
echo "   - Container Registry: $ACR_NAME"
echo "   - ML Workspace: $WORKSPACE_NAME"
echo "   - Container App: $APP_NAME"
echo "   - Storage Account: $STORAGE_NAME"
echo "   - Key Vault: $KEYVAULT_NAME"
echo ""
echo "💡 Next Steps:"
echo "1. Register models: python azure_model_registration.py"
echo "2. Set up monitoring and alerts"
echo "3. Configure CI/CD pipeline"
echo "4. Test the deployed endpoints"
echo ""
echo "🎯 Test your deployment:"
echo "curl https://$APP_URL/health"
echo "curl https://$APP_URL/api/v1/model/status"