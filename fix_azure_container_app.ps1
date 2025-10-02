# Fix Azure Container App Issues
Write-Host "🔧 Fixing Azure Container App Configuration..." -ForegroundColor Cyan
Write-Host ""

$appName = "smartstock-ai-app"
$resourceGroup = "smartstock-ai-rg"

Write-Host "📋 Step 1: Fixing Environment Variables..." -ForegroundColor Yellow
az containerapp update --name $appName --resource-group $resourceGroup --set-env-vars AZURE_ML_WORKSPACE=smartstock-ml-workspace AZURE_RESOURCE_GROUP=smartstock-ai-rg PORT=8000

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Environment variables updated!" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to update" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "⏳ Waiting 30 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

Write-Host ""
Write-Host "🔄 Checking Status..." -ForegroundColor Yellow
az containerapp show --name $appName --resource-group $resourceGroup --query '{name:name,provisioningState:properties.provisioningState,runningStatus:properties.runningStatus}' --output table

Write-Host ""
Write-Host "📊 Checking Replicas..." -ForegroundColor Yellow
az containerapp revision list --name $appName --resource-group $resourceGroup --query '[0].{name:name,replicas:properties.replicas,active:properties.active}' --output table

Write-Host ""
Write-Host "🌐 Application URL:" -ForegroundColor Yellow
$appUrl = az containerapp show --name $appName --resource-group $resourceGroup --query 'properties.configuration.ingress.fqdn' --output tsv
if ($appUrl) {
    Write-Host "   https://$appUrl" -ForegroundColor Cyan
    Write-Host "   Health: https://$appUrl/health" -ForegroundColor White
    Write-Host "   Docs: https://$appUrl/docs" -ForegroundColor White
}

Write-Host ""
Write-Host "📋 Recent System Logs:" -ForegroundColor Yellow
az containerapp logs show --name $appName --resource-group $resourceGroup --type system --tail 20

Write-Host ""
Write-Host "✨ Done!" -ForegroundColor Green
