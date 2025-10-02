# 🖱️ Azure UI Deployment Guide for SmartStockAI

## **📋 Complete Step-by-Step Azure Portal Deployment**

This guide shows how to deploy SmartStockAI using **only the Azure Portal UI** - no command line required! Perfect for visual learners and those who prefer point-and-click deployment.

---

## **🎯 What We'll Create Using Azure Portal**

- ✅ **Resource Group** - Container for all resources
- ✅ **Azure Container Registry** - Store Docker images
- ✅ **Azure Machine Learning Studio** - ML model management
- ✅ **Azure Container Apps** - Host the application
- ✅ **Azure Storage Account** - Store data and models
- ✅ **Azure Key Vault** - Secure secrets management
- ✅ **Application Insights** - Monitoring and analytics

---

## **🚀 Step 1: Create Resource Group**

### **Navigate to Resource Groups**

1. Go to **Azure Portal**: <https://portal.azure.com>
2. Sign in with your Azure account
3. In the search bar at the top, type **"Resource groups"**
4. Click on **"Resource groups"** from the results

### **Create New Resource Group**

1. Click **"+ Create"** button (top left)
2. Fill in the details:
   - **Subscription**: Select your subscription
   - **Resource group name**: `smartstock-ai-rg`
   - **Region**: `UK West`
3. Click **"Review + create"**
4. Click **"Create"**

✅ **Result**: You now have a resource group called `smartstock-ai-rg`

---

## **🐳 Step 2: Create Azure Container Registry**

### **Navigate to Container Registries**

1. In Azure Portal search bar, type **"Container registries"**
2. Click on **"Container registries"** from results
3. Click **"+ Create"** button

### **Configure Container Registry**

1. **Basics Tab**:

   - **Subscription**: Select your subscription
   - **Resource group**: Select `smartstock-ai-rg`
   - **Registry name**: `smartstockai` (must be globally unique)
   - **Location**: `UK West`
   - **SKU**: `Standard`

2. **Networking Tab**:

   - **Public access**: `All networks`

3. **Encryption Tab**:

   - Leave defaults

4. Click **"Review + create"**
5. Click **"Create"**

### **Enable Admin User**

1. Once created, go to your Container Registry
2. In left menu, click **"Access keys"**
3. Toggle **"Admin user"** to **Enabled**
4. **Save** the username and password (you'll need these later)

✅ **Result**: Container registry `smartstockai.azurecr.io` is ready

---

## **🤖 Step 3: Create Azure Machine Learning Workspace**

### **Navigate to Machine Learning**

1. In Azure Portal search bar, type **"Machine Learning"**
2. Click on **"Machine Learning"** from results
3. Click **"+ Create"** button

### **Configure ML Workspace**

1. **Basics Tab**:

   - **Subscription**: Select your subscription
   - **Resource group**: Select `smartstock-ai-rg`
   - **Workspace name**: `smartstock-ml-workspace`
   - **Region**: `UK West`

2. **Networking Tab**:

   - **Connectivity method**: `Public endpoint`

3. **Advanced Tab**:

   - **Storage account**: Create new (auto-generated name)
   - **Key vault**: Create new (auto-generated name)
   - **Application insights**: Create new (auto-generated name)
   - **Container registry**: Select `smartstockai` (the one we just created)

4. Click **"Review + create"**
5. Click **"Create"**

✅ **Result**: ML workspace with all supporting services created

---

## **💾 Step 4: Create Storage Account (Additional)**

### **Navigate to Storage Accounts**

1. In Azure Portal search bar, type **"Storage accounts"**
2. Click on **"Storage accounts"** from results
3. Click **"+ Create"** button

### **Configure Storage Account**

1. **Basics Tab**:

   - **Subscription**: Select your subscription
   - **Resource group**: Select `smartstock-ai-rg`
   - **Storage account name**: `smartstockaistorage` (must be globally unique)
   - **Region**: `UK West`
   - **Performance**: `Standard`
   - **Redundancy**: `Locally-redundant storage (LRS)`

2. **Advanced Tab**:

   - Leave defaults

3. **Networking Tab**:

   - **Connectivity method**: `Enable public access from all networks`

4. Click **"Review + create"**
5. Click **"Create"**

✅ **Result**: Storage account for data and model files

---

## **🔐 Step 5: Create Key Vault**

### **Navigate to Key Vaults**

1. In Azure Portal search bar, type **"Key vaults"**
2. Click on **"Key vaults"** from results
3. Click **"+ Create"** button

### **Configure Key Vault**

1. **Basics Tab**:

   - **Subscription**: Select your subscription
   - **Resource group**: Select `smartstock-ai-rg`
   - **Key vault name**: `smartstock-keyvault` (must be globally unique)
   - **Region**: `UK West`
   - **Pricing tier**: `Standard`

2. **Access Policy Tab**:

   - **Permission model**: `Vault access policy`
   - Add yourself with full permissions

3. **Networking Tab**:

   - **Connectivity method**: `Public endpoint (all networks)`

4. Click **"Review + create"**
5. Click **"Create"**

✅ **Result**: Secure key vault for storing secrets

---

## **📊 Step 6: Upload Your Docker Image**

### **Prepare Your Local Environment**

Since we need to upload the Docker image, you'll need Docker Desktop installed locally:

1. **Install Docker Desktop**: <https://www.docker.com/products/docker-desktop/>
2. **Build your image locally**:

   ```bash
   docker build -f Dockerfile.azure -t smartstock-ai:latest .
   ```

### **Push Image via Azure Portal**

1. Go to your **Container Registry** (`smartstockai`)
2. In left menu, click **"Repositories"**
3. You can use **Azure Cloud Shell** (click shell icon in top bar):

   ```bash
   # Login to your registry
   az acr login --name smartstockai

   # Tag and push your image
   docker tag smartstock-ai:latest smartstockai.azurecr.io/smartstock-ai:latest
   docker push smartstockai.azurecr.io/smartstock-ai:latest
   ```

✅ **Result**: Your SmartStockAI image is now in Azure Container Registry

---

## **🚀 Step 7: Create Container Apps Environment**

### **Navigate to Container Apps**

1. In Azure Portal search bar, type **"Container Apps"**
2. Click on **"Container Apps"** from results
3. Click **"+ Create"** button

### **Create Container Apps Environment First**

1. Click **"Create Container Apps environment"**
2. **Basics Tab**:

   - **Subscription**: Select your subscription
   - **Resource group**: Select `smartstock-ai-rg`
   - **Environment name**: `smartstock-env`
   - **Region**: `UK West`

3. **Monitoring Tab**:

   - **Log Analytics workspace**: Create new or use existing

4. Click **"Review + create"**
5. Click **"Create"**

✅ **Result**: Container Apps environment ready for deployment

---

## **🌐 Step 8: Deploy SmartStockAI Container App**

### **Create Container App**

1. Go back to **Container Apps** main page
2. Click **"+ Create"** button
3. Select **"Container App"**

### **Configure Container App**

1. **Basics Tab**:

   - **Subscription**: Select your subscription
   - **Resource group**: Select `smartstock-ai-rg`
   - **Container app name**: `smartstock-ai-app`
   - **Region**: `UK West`
   - **Container Apps Environment**: Select `smartstock-env`

2. **Container Tab**:

   - **Use quickstart image**: Uncheck this
   - **Image source**: `Azure Container Registry`
   - **Registry**: Select `smartstockai`
   - **Image**: `smartstock-ai`
   - **Image tag**: `latest`
   - **CPU and Memory**:
     - **CPU cores**: `1.0`
     - **Memory (Gi)**: `2.0`

3. **Ingress Tab**:

   - **Ingress**: `Enabled`
   - **Ingress traffic**: `Accepting traffic from anywhere`
   - **Ingress type**: `HTTP`
   - **Target port**: `8000`

4. **Authentication Tab**:
   - Leave as default (no authentication)

### **Configure Registry Authentication**

1. In **Container Tab**, click **"Registry authentication"**
2. **Registry**: Select your `smartstockai` registry
3. **Username**: Use the admin username from Step 2
4. **Password**: Use the admin password from Step 2

### **Set Environment Variables**

1. In **Container Tab**, scroll to **"Environment variables"**
2. Add these variables:
   - **Name**: `AZURE_ML_WORKSPACE`, **Value**: `smartstock-ml-workspace`
   - **Name**: `AZURE_RESOURCE_GROUP`, **Value**: `smartstock-ai-rg`

### **Configure Scaling**

1. **Scale Tab**:
   - **Min replicas**: `1`
   - **Max replicas**: `10`
   - **Scale rule**: Add HTTP scale rule
     - **Concurrent requests**: `30`

### **Deploy**

1. Click **"Review + create"**
2. Review all settings
3. Click **"Create"**

✅ **Result**: SmartStockAI is now deployed and running!

---

## **🔍 Step 9: Verify Deployment**

### **Get Application URL**

1. Go to your **Container App** (`smartstock-ai-app`)
2. In the **Overview** section, find **"Application Url"**
3. Copy the URL (something like: `https://smartstock-ai-app.azurecontainerapps.io`)

### **Test Your Deployment**

1. **Health Check**: Open `https://your-app-url/health`
2. **API Documentation**: Open `https://your-app-url/docs`
3. **Model Status**: Open `https://your-app-url/api/v1/model/status`

✅ **Result**: Your SmartStockAI is live and accessible!

---

## **📊 Step 10: Set Up Monitoring**

### **Application Insights**

1. Go to your **ML Workspace** resources
2. Find the **Application Insights** resource (auto-created)
3. Click on it to open Application Insights
4. Explore:
   - **Live Metrics**: Real-time performance
   - **Performance**: Response times and dependencies
   - **Failures**: Error tracking
   - **Users**: Usage analytics

### **Container App Monitoring**

1. Go to your **Container App** (`smartstock-ai-app`)
2. In left menu, click **"Monitoring"**
3. Explore:
   - **Metrics**: CPU, Memory, Request count
   - **Logs**: Application logs and system logs
   - **Log stream**: Real-time log viewing

---

## **💰 Step 11: Cost Management**

### **Set Up Budget Alerts**

1. In Azure Portal search bar, type **"Cost Management + Billing"**
2. Click on **"Cost Management + Billing"**
3. In left menu, click **"Cost Management"** → **"Budgets"**
4. Click **"+ Add"**
5. Configure budget:
   - **Scope**: Select your subscription
   - **Budget name**: `SmartStockAI-Budget`
   - **Reset period**: `Monthly`
   - **Budget amount**: `£100` (or your preferred limit)
6. Set up alerts at 80%, 90%, and 100% of budget
7. Click **"Create"**

### **Monitor Costs**

1. Go to **Cost Management** → **"Cost analysis"**
2. Filter by **Resource group**: `smartstock-ai-rg`
3. View costs by:
   - **Service name** (to see which Azure services cost most)
   - **Resource** (to see individual resource costs)
   - **Time** (daily/monthly trends)

---

## **🔧 Step 12: Configure Auto-Scaling**

### **Set Up Scaling Rules**

1. Go to your **Container App** (`smartstock-ai-app`)
2. In left menu, click **"Scale and replicas"**
3. Click **"Edit and deploy"**
4. In **Scale** section:
   - **Min replicas**: `1`
   - **Max replicas**: `10`
5. Add **HTTP scaling rule**:
   - **Rule name**: `http-requests`
   - **Concurrent requests**: `30`
6. Add **CPU scaling rule**:
   - **Rule name**: `cpu-usage`
   - **CPU utilization**: `70%`
7. Click **"Create"**

---

## **🚨 Step 13: Set Up Alerts**

### **Create Metric Alerts**

1. Go to your **Container App** (`smartstock-ai-app`)
2. In left menu, click **"Alerts"**
3. Click **"+ Create"** → **"Alert rule"**

### **High CPU Alert**

1. **Condition**:
   - **Signal name**: `CPU Usage`
   - **Operator**: `Greater than`
   - **Threshold value**: `80`
   - **Evaluation frequency**: `5 minutes`
2. **Actions**:
   - Create **Action Group** to send email notifications
3. **Alert rule name**: `SmartStock-High-CPU`
4. Click **"Create alert rule"**

### **High Memory Alert**

1. Repeat above process for **Memory Usage** > 1.5 GB

---

## **📈 Step 14: Dashboard Creation**

### **Create Custom Dashboard**

1. In Azure Portal, click **"Dashboard"** (left menu)
2. Click **"+ New dashboard"** → **"Custom"**
3. **Dashboard name**: `SmartStockAI Monitoring`

### **Add Tiles**

1. **Add Container App Metrics**:

   - Drag **"Metrics chart"** tile
   - **Resource**: Select your Container App
   - **Metrics**: CPU Usage, Memory Usage, Request Count

2. **Add Cost Information**:

   - Drag **"Cost analysis"** tile
   - **Scope**: Your resource group

3. **Add Application Insights**:

   - Drag **"Application Insights"** tile
   - **Resource**: Your Application Insights instance

4. **Save Dashboard**

---

## **🎯 Step 15: Testing Your Deployment**

### **Test API Endpoints**

1. **Health Check**:

   - URL: `https://your-app-url/health`
   - Expected: `{"status": "healthy"}`

2. **Model Status**:

   - URL: `https://your-app-url/api/v1/model/status`
   - Expected: Model information with accuracies

3. **Make Prediction**:
   - URL: `https://your-app-url/docs`
   - Use Swagger UI to test `/api/v1/predict` endpoint
   - Input: `{"product_code": "Product_0001", "warehouse": "Whse_J", "days_ahead": 7}`

### **Performance Testing**

1. Go to **Application Insights** → **"Performance"**
2. Monitor response times and throughput
3. Check for any errors or slow requests

---

## **📋 Deployment Checklist**

### **✅ Pre-Deployment**

- [ ] Azure subscription active
- [ ] Docker image built locally
- [ ] All required files ready (models, code)

### **✅ Azure Resources Created**

- [ ] Resource Group: `smartstock-ai-rg`
- [ ] Container Registry: `smartstockai`
- [ ] ML Workspace: `smartstock-ml-workspace`
- [ ] Storage Account: `smartstockaistorage`
- [ ] Key Vault: `smartstock-keyvault`
- [ ] Container Apps Environment: `smartstock-env`
- [ ] Container App: `smartstock-ai-app`

### **✅ Configuration Complete**

- [ ] Docker image pushed to registry
- [ ] Container app deployed and running
- [ ] Ingress configured (port 8000)
- [ ] Environment variables set
- [ ] Scaling rules configured
- [ ] Monitoring enabled

### **✅ Testing Complete**

- [ ] Health endpoint responding
- [ ] API documentation accessible
- [ ] Model status endpoint working
- [ ] Prediction endpoint functional
- [ ] Monitoring data flowing

### **✅ Production Ready**

- [ ] Budget alerts configured
- [ ] Performance monitoring active
- [ ] Error alerting set up
- [ ] Auto-scaling working
- [ ] Security configured

---

## **💡 Troubleshooting Common Issues**

### **Container App Won't Start**

1. Check **Logs** in Container App → **Monitoring** → **Log stream**
2. Verify **Environment variables** are set correctly
3. Check **Registry authentication** credentials
4. Ensure **Target port** is set to `8000`

### **Can't Access Application**

1. Verify **Ingress** is enabled
2. Check **Ingress traffic** is set to "Accepting traffic from anywhere"
3. Confirm **Target port** matches your app port (8000)
4. Check **Application URL** in Container App overview

### **High Costs**

1. Review **Scaling settings** - reduce max replicas if needed
2. Check **Resource allocation** - reduce CPU/memory if possible
3. Set up **Budget alerts** for early warning
4. Use **Cost analysis** to identify expensive resources

### **Performance Issues**

1. Check **Application Insights** for slow requests
2. Review **Container metrics** for resource usage
3. Adjust **Scaling rules** for better performance
4. Consider increasing **CPU/Memory allocation**

---

## **🎉 Congratulations!**

**You've successfully deployed SmartStockAI to Azure using only the Portal UI!**

### **🌐 Your Live Application**

- **Application URL**: `https://smartstock-ai-app.azurecontainerapps.io`
- **API Documentation**: `https://your-app-url/docs`
- **Health Check**: `https://your-app-url/health`

### **📊 Monitoring & Management**

- **Azure Portal Dashboard**: Custom monitoring dashboard
- **Application Insights**: Performance and usage analytics
- **Cost Management**: Budget tracking and optimization
- **Alerts**: Automated notifications for issues

### **🚀 Next Steps**

1. **Register your ML models** in Azure ML Studio
2. **Set up CI/CD pipeline** for automated deployments
3. **Configure custom domain** for professional URL
4. **Implement authentication** for production security
5. **Scale based on usage** patterns and requirements

**Your SmartStockAI system is now running on enterprise-grade Azure infrastructure with full monitoring, scaling, and cost management!** 🌟
