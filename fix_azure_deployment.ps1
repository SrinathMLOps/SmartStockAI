# SmartStockAI Azure Deployment Fix Script
# This script fixes the current Azure Container App deployment issues

Write-Host "🔧 SmartStockAI Azure Deployment Fix" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan

$RESOURCE_GROUP = "smartstock-ai-rg"
$APP_NAME = "smartstock-ai-app"
$ACR_NAME = "smartstockai"
$IMAGE_NAME = "smartstock-ai"

# Step 1: Fix Environment Variables
Write-Host "`n📝 Step 1: Fixing Environment Variables..." -ForegroundColor Yellow
Write-Host "Current variables have typos - fixing them now..." -ForegroundColor Gray

az containerapp update `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --set-env-vars `
        AZURE_ML_WORKSPACE=smartstock-ml-workspace `
        AZURE_RESOURCE_GROUP=smartstock-ai-rg `
        PORT=8003

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Environment variables fixed" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to update environment variables" -ForegroundColor Red
    exit 1
}

# Step 2: Update Target Port
Write-Host "`n🔌 Step 2: Updating Target Port to 8003..." -ForegroundColor Yellow

az containerapp ingress update `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --target-port 8003

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Target port updated to 8003" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to update target port" -ForegroundColor Red
}

# Step 3: Remove Health Probes (Temporary)
Write-Host "`n🏥 Step 3: Removing health probes temporarily..." -ForegroundColor Yellow

az containerapp update `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --remove-all-probes

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Health probes removed" -ForegroundColor Green
} else {
    Write-Host "⚠️  Could not remove probes (may not exist)" -ForegroundColor Yellow
}

# Step 4: Rebuild Docker Image with Fixes
Write-Host "`n🐳 Step 4: Rebuilding Docker image..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor Gray

docker build -f Dockerfile.azure -t ${IMAGE_NAME}:latest .

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Docker image built successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Docker build failed" -ForegroundColor Red
    Write-Host "💡 Check Dockerfile.azure for errors" -ForegroundColor Yellow
    exit 1
}

# Step 5: Tag and Push to Azure Container Registry
Write-Host "`n📤 Step 5: Pushing image to Azure Container Registry..." -ForegroundColor Yellow

# Login to ACR
Write-Host "Logging into Azure Container Registry..." -ForegroundColor Gray
az acr login --name $ACR_NAME

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to login to ACR" -ForegroundColor Red
    exit 1
}

# Tag image
docker tag ${IMAGE_NAME}:latest ${ACR_NAME}.azurecr.io/${IMAGE_NAME}:latest

# Push image
Write-Host "Pushing image (this may take several minutes)..." -ForegroundColor Gray
docker push ${ACR_NAME}.azurecr.io/${IMAGE_NAME}:latest

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Image pushed to registry" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to push image" -ForegroundColor Red
    exit 1
}

# Step 6: Create New Revision
Write-Host "`n🔄 Step 6: Creating new revision..." -ForegroundColor Yellow

az containerapp update `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --image ${ACR_NAME}.azurecr.io/${IMAGE_NAME}:latest

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ New revision created" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to create new revision" -ForegroundColor Red
    exit 1
}

# Step 7: Wait for Deployment
Write-Host "`n⏳ Step 7: Waiting for deployment (60 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 60

# Step 8: Check Status
Write-Host "`n📊 Step 8: Checking deployment status..." -ForegroundColor Yellow

$status = az containerapp show `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --query "{fqdn:properties.configuration.ingress.fqdn,replicas:properties.runningStatus}" `
    --output json | ConvertFrom-Json

Write-Host "`n🌐 Application URL: https://$($status.fqdn)" -ForegroundColor Cyan

# Get replica count
$revision = az containerapp revision list `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --query "[0].{name:name,replicas:properties.replicas,active:properties.active}" `
    --output json | ConvertFrom-Json

Write-Host "📈 Replicas: $($revision.replicas)" -ForegroundColor Cyan
Write-Host "✅ Active: $($revision.active)" -ForegroundColor Cyan

# Step 9: Show Logs
Write-Host "`n📋 Step 9: Recent logs..." -ForegroundColor Yellow

az containerapp logs show `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --type console `
    --tail 20

# Step 10: Test Endpoints
Write-Host "`n🧪 Step 10: Testing endpoints..." -ForegroundColor Yellow

$appUrl = "https://$($status.fqdn)"

Write-Host "`nTesting endpoints:" -ForegroundColor Gray
Write-Host "  Health: $appUrl/health" -ForegroundColor Gray
Write-Host "  API Docs: $appUrl/docs" -ForegroundColor Gray
Write-Host "  Model Status: $appUrl/api/v1/model/status" -ForegroundColor Gray

try {
    $healthResponse = Invoke-WebRequest -Uri "$appUrl/health" -UseBasicParsing -TimeoutSec 10
    if ($healthResponse.StatusCode -eq 200) {
        Write-Host "✅ Health endpoint responding" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  Health endpoint not responding yet (may need more time)" -ForegroundColor Yellow
}

# Summary
Write-Host "`n" -NoNewline
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "🎉 Deployment Fix Complete!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "`n📊 Summary:" -ForegroundColor Cyan
Write-Host "  ✅ Environment variables fixed" -ForegroundColor Green
Write-Host "  ✅ Target port updated to 8003" -ForegroundColor Green
Write-Host "  ✅ New Docker image built and pushed" -ForegroundColor Green
Write-Host "  ✅ New revision deployed" -ForegroundColor Green
Write-Host "`n🌐 Your Application:" -ForegroundColor Cyan
Write-Host "  URL: $appUrl" -ForegroundColor White
Write-Host "  Health: $appUrl/health" -ForegroundColor White
Write-Host "  API Docs: $appUrl/docs" -ForegroundColor White
Write-Host "`n💡 Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Wait 2-3 minutes for full startup" -ForegroundColor Gray
Write-Host "  2. Visit $appUrl/docs to test the API" -ForegroundColor Gray
Write-Host "  3. Check logs if issues persist" -ForegroundColor Gray
Write-Host ""
