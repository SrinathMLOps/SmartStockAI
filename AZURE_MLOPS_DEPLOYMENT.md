# 🚀 Azure MLOps Deployment Guide for SmartStockAI

## **📋 Complete Azure MLOps Architecture**

This guide shows how to deploy SmartStockAI using Azure's enterprise MLOps services for production-grade scalability, monitoring, and cost optimization.

---

## **🏗️ Azure Architecture Overview**

```mermaid
graph TB
    subgraph "Azure MLOps Pipeline"
        A[Azure DevOps] --> B[Azure ML Studio]
        B --> C[Azure Container Registry]
        C --> D[Azure Container Apps]
        D --> E[Azure Application Insights]
        
        F[Azure Blob Storage] --> B
        G[Azure Key Vault] --> D
        H[Azure Monitor] --> E
        I[Azure Cost Management] --> J[FinOps Dashboard]
    end
    
    subgraph "Data & Models"
        K[Historical Data] --> F
        L[Trained Models] --> B
        M[Model Registry] --> B
    end
    
    subgraph "Production Services"
        D --> N[FastAPI Service]
        D --> O[Streamlit Dashboard]
        P[Azure Load Balancer] --> D
    end
```

---

## **🔧 Prerequisites**

### **Azure Services Required**
- Azure Machine Learning Studio
- Azure Container Registry
- Azure Container Apps
- Azure Blob Storage
- Azure Key Vault
- Azure Application Insights
- Azure DevOps (optional)

### **Local Tools**
```bash
# Install Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Install Azure ML CLI extension
az extension add -n ml

# Login to Azure
az login
```

---

## **📦 Step 1: Azure Resource Setup**

### **Create Resource Group**
```bash
# Set variables
RESOURCE_GROUP="smartstock-ai-rg"
LOCATION="uksouth"
SUBSCRIPTION_ID="your-subscription-id"

# Create resource group
az group create \
    --name $RESOURCE_GROUP \
    --location $LOCATION
```

### **Create Azure ML Workspace**
```bash
# Create ML workspace
az ml workspace create \
    --name "smartstock-ml-workspace" \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION
```

### **Create Container Registry**
```bash
# Create container registry
az acr create \
    --name "smartstockai" \
    --resource-group $RESOURCE_GROUP \
    --sku Standard \
    --admin-enabled true
```

### **Create Storage Account**
```bash
# Create storage account
az storage account create \
    --name "smartstockaistorage" \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --sku Standard_LRS
```

---

## **🐳 Step 2: Containerization for Azure**

### **Azure-Optimized Dockerfile**
```dockerfile
# Dockerfile.azure
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Azure-specific packages
RUN pip install \
    azureml-core \
    azure-storage-blob \
    azure-keyvault-secrets \
    azure-monitor-opentelemetry \
    opencensus-ext-azure

# Copy application code
COPY smartstock_ai/ ./smartstock_ai/
COPY models/ ./models/
COPY config/ ./config/
COPY working_api.py .

# Create non-root user for security
RUN useradd -m -u 1000 smartstock && chown -R smartstock:smartstock /app
USER smartstock

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Start command
CMD ["python", "working_api.py"]
```

### **Build and Push to Azure Container Registry**
```bash
# Build image
docker build -f Dockerfile.azure -t smartstock-ai:latest .

# Tag for ACR
docker tag smartstock-ai:latest smartstockai.azurecr.io/smartstock-ai:latest

# Login to ACR
az acr login --name smartstockai

# Push to ACR
docker push smartstockai.azurecr.io/smartstock-ai:latest
```

---

## **🤖 Step 3: Azure ML Model Registration**

### **Model Registration Script**
```python
# azure_model_registration.py
from azureml.core import Workspace, Model, Environment
from azureml.core.model import InferenceConfig
import joblib
import pickle

def register_models():
    # Connect to workspace
    ws = Workspace.from_config()
    
    # Register Gradient Boosting Model
    gb_model = Model.register(
        workspace=ws,
        model_path="models/sklearn_short_term_model.joblib",
        model_name="smartstock-gradient-boosting",
        tags={"type": "gradient_boosting", "accuracy": "0.85"},
        description="Gradient Boosting model for short-term demand forecasting"
    )
    
    # Register LSTM Model
    lstm_model = Model.register(
        workspace=ws,
        model_path="models/lstm_seasonal_model.pkl",
        model_name="smartstock-lstm",
        tags={"type": "lstm", "accuracy": "0.78"},
        description="LSTM model for seasonal demand patterns"
    )
    
    # Register Anomaly Detection Model
    anomaly_model = Model.register(
        workspace=ws,
        model_path="models/anomaly_detector.pkl",
        model_name="smartstock-anomaly-detector",
        tags={"type": "anomaly_detection", "accuracy": "0.92"},
        description="Isolation Forest model for anomaly detection"
    )
    
    print("✅ All models registered successfully!")
    return gb_model, lstm_model, anomaly_model

if __name__ == "__main__":
    register_models()
```

### **Azure ML Configuration**
```json
{
    "subscription_id": "your-subscription-id",
    "resource_group": "smartstock-ai-rg",
    "workspace_name": "smartstock-ml-workspace"
}
```

---

## **🚀 Step 4: Azure Container Apps Deployment**

### **Container App Configuration**
```yaml
# containerapp.yaml
apiVersion: 2022-03-01
location: uksouth
name: smartstock-ai-app
properties:
  managedEnvironmentId: /subscriptions/{subscription-id}/resourceGroups/smartstock-ai-rg/providers/Microsoft.App/managedEnvironments/smartstock-env
  configuration:
    secrets:
    - name: registry-password
      value: {acr-password}
    registries:
    - server: smartstockai.azurecr.io
      username: smartstockai
      passwordSecretRef: registry-password
    ingress:
      external: true
      targetPort: 8000
      traffic:
      - weight: 100
        latestRevision: true
  template:
    containers:
    - image: smartstockai.azurecr.io/smartstock-ai:latest
      name: smartstock-ai
      resources:
        cpu: 1.0
        memory: 2Gi
      env:
      - name: AZURE_ML_WORKSPACE
        value: "smartstock-ml-workspace"
      - name: AZURE_RESOURCE_GROUP
        value: "smartstock-ai-rg"
    scale:
      minReplicas: 1
      maxReplicas: 10
      rules:
      - name: http-scaling
        http:
          metadata:
            concurrentRequests: "30"
```

### **Deploy Container App**
```bash
# Create Container Apps environment
az containerapp env create \
    --name "smartstock-env" \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION

# Deploy the application
az containerapp create \
    --name "smartstock-ai-app" \
    --resource-group $RESOURCE_GROUP \
    --environment "smartstock-env" \
    --image "smartstockai.azurecr.io/smartstock-ai:latest" \
    --target-port 8000 \
    --ingress external \
    --min-replicas 1 \
    --max-replicas 10 \
    --cpu 1.0 \
    --memory 2Gi
```

---

## **💰 Cost Optimization Strategies**

### **Azure Cost Management**
- **Reserved Instances**: Save 30-50% on compute costs
- **Auto-scaling**: Scale down during low usage periods
- **Spot Instances**: Use for non-critical workloads
- **Resource Tagging**: Track costs by project/environment
- **Budget Alerts**: Set spending limits and notifications

### **Estimated Monthly Costs**
- **Container Apps**: £50-200/month (depending on scale)
- **Azure ML Studio**: £20-100/month
- **Storage**: £10-50/month
- **Application Insights**: £20-80/month
- **Total**: £100-430/month for production deployment

---

## **🚀 Deployment Commands Summary**

```bash
# 1. Setup Azure resources
az group create --name smartstock-ai-rg --location uksouth

# 2. Build and deploy
docker build -f Dockerfile.azure -t smartstock-ai:latest .
az acr login --name smartstockai
docker tag smartstock-ai:latest smartstockai.azurecr.io/smartstock-ai:latest
docker push smartstockai.azurecr.io/smartstock-ai:latest

# 3. Deploy to Container Apps
az containerapp create \
    --name "smartstock-ai-app" \
    --resource-group "smartstock-ai-rg" \
    --environment "smartstock-env" \
    --image "smartstockai.azurecr.io/smartstock-ai:latest" \
    --target-port 8000 \
    --ingress external

# 4. Verify deployment
curl https://smartstock-ai-app.azurecontainerapps.io/health
```

**Your SmartStockAI system is now ready for enterprise-grade Azure deployment with full MLOps capabilities!** 🌟