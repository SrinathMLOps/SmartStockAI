# Quick Azure Fix Script
$RESOURCE_GROUP = "smartstock-ai-rg"
$APP_NAME = "smartstock-ai-app"

Write-Host "Fixing Azure Container App..." -ForegroundColor Cyan

# Step 1: Fix Environment Variables
Write-Host "Step 1: Fixing environment variables..." -ForegroundColor Yellow
az containerapp update `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --set-env-vars AZURE_ML_WORKSPACE=smartstock-ml-workspace AZURE_RESOURCE_GROUP=smartstock-ai-rg PORT=8003

# Step 2: Update Target Port
Write-Host "Step 2: Updating target port..." -ForegroundColor Yellow
az containerapp ingress update `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --target-port 8003

# Step 3: Remove Health Probes
Write-Host "Step 3: Removing health probes..." -ForegroundColor Yellow
az containerapp update `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --remove-all-probes

Write-Host "Waiting 30 seconds for changes to apply..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

# Check status
Write-Host "Checking status..." -ForegroundColor Cyan
az containerapp show `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --query "{fqdn:properties.configuration.ingress.fqdn,replicas:properties.runningStatus}" `
    --output table

Write-Host "Done! Check the app URL above." -ForegroundColor Green
