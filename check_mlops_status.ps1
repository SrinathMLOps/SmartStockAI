# SmartStockAI MLOps Status Checker

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "SmartStockAI MLOps Status Check" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan

$RESOURCE_GROUP = "smartstock-ai-rg"
$WORKSPACE = "smartstock-ml-workspace"
$ACR_NAME = "smartstockai"
$APP_NAME = "smartstock-ai-app"

# 1. Check ML Workspace
Write-Host "`n1. Azure ML Workspace:" -ForegroundColor Yellow
az ml workspace show --name $WORKSPACE --resource-group $RESOURCE_GROUP --query "{name:name,location:location}" --output table

# 2. Check Registered Models
Write-Host "`n2. Registered Models in Azure ML:" -ForegroundColor Yellow
$models = az ml model list --workspace-name $WORKSPACE --resource-group $RESOURCE_GROUP --output json | ConvertFrom-Json
if ($models.Count -eq 0) {
    Write-Host "  No models registered yet" -ForegroundColor Red
    Write-Host "  Run: python azure_model_registration.py" -ForegroundColor Gray
} else {
    Write-Host "  Found $($models.Count) registered models" -ForegroundColor Green
    $models | ForEach-Object { Write-Host "    - $($_.name) v$($_.version)" -ForegroundColor White }
}

# 3. Check Container Registry Images
Write-Host "`n3. Container Registry Images:" -ForegroundColor Yellow
$images = az acr repository show-tags --name $ACR_NAME --repository smartstock-ai --output json | ConvertFrom-Json
Write-Host "  Found $($images.Count) image versions" -ForegroundColor Green
$images | Select-Object -Last 3 | ForEach-Object { Write-Host "    - smartstock-ai:$_" -ForegroundColor White }

# 4. Check Container App Status
Write-Host "`n4. Container App Deployment:" -ForegroundColor Yellow
az containerapp show --name $APP_NAME --resource-group $RESOURCE_GROUP --query "{name:name,status:properties.runningStatus,url:properties.configuration.ingress.fqdn}" --output table

# 5. Check Revisions (Deployment History)
Write-Host "`n5. Deployment History (Revisions):" -ForegroundColor Yellow
az containerapp revision list --name $APP_NAME --resource-group $RESOURCE_GROUP --query "[].{name:name,active:properties.active,created:properties.createdTime}" --output table

# 6. Check if CI/CD is set up
Write-Host "`n6. CI/CD Pipeline:" -ForegroundColor Yellow
if (Test-Path "azure-pipelines.yml") {
    Write-Host "  azure-pipelines.yml exists" -ForegroundColor Green
    Write-Host "  Status: Not connected to Azure DevOps yet" -ForegroundColor Yellow
} else {
    Write-Host "  No pipeline configuration found" -ForegroundColor Red
}

# 7. MLOps Maturity Assessment
Write-Host "`n==================================" -ForegroundColor Cyan
Write-Host "MLOps Maturity Assessment" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan

Write-Host "`nLevel 0 - Manual (Current):" -ForegroundColor Yellow
Write-Host "  [X] Models trained locally" -ForegroundColor Green
Write-Host "  [X] Manual deployment to Azure" -ForegroundColor Green
Write-Host "  [X] Container-based deployment" -ForegroundColor Green

Write-Host "`nLevel 1 - Automated Training:" -ForegroundColor Yellow
if ($models.Count -gt 0) {
    Write-Host "  [X] Models registered in Azure ML" -ForegroundColor Green
} else {
    Write-Host "  [ ] Models registered in Azure ML" -ForegroundColor Red
}
Write-Host "  [ ] Automated retraining pipeline" -ForegroundColor Red
Write-Host "  [ ] Experiment tracking (MLflow)" -ForegroundColor Red

Write-Host "`nLevel 2 - Automated Deployment:" -ForegroundColor Yellow
Write-Host "  [ ] CI/CD pipeline active" -ForegroundColor Red
Write-Host "  [ ] Automated testing" -ForegroundColor Red
Write-Host "  [ ] Blue-green deployment" -ForegroundColor Red

Write-Host "`nLevel 3 - Full MLOps:" -ForegroundColor Yellow
Write-Host "  [ ] Model monitoring & drift detection" -ForegroundColor Red
Write-Host "  [ ] Automated rollback" -ForegroundColor Red
Write-Host "  [ ] A/B testing" -ForegroundColor Red
Write-Host "  [ ] FinOps dashboard" -ForegroundColor Red

# Summary
Write-Host "`n==================================" -ForegroundColor Cyan
Write-Host "Summary & Next Steps" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan

Write-Host "`nCurrent Status: Level 0 (Manual MLOps)" -ForegroundColor Yellow
Write-Host "`nTo Progress to Level 1:" -ForegroundColor Cyan
Write-Host "  1. Register models: python azure_model_registration.py" -ForegroundColor White
Write-Host "  2. Set up experiment tracking" -ForegroundColor White
Write-Host "  3. Create automated training pipeline" -ForegroundColor White

Write-Host "`nTo Progress to Level 2:" -ForegroundColor Cyan
Write-Host "  1. Connect azure-pipelines.yml to Azure DevOps" -ForegroundColor White
Write-Host "  2. Set up automated testing" -ForegroundColor White
Write-Host "  3. Implement deployment automation" -ForegroundColor White

Write-Host "`nDocumentation:" -ForegroundColor Cyan
Write-Host "  - MLOps Spec: .kiro/specs/smartstock-ai-mlops/" -ForegroundColor White
Write-Host "  - Tasks: .kiro/specs/smartstock-ai-mlops/tasks.md" -ForegroundColor White
Write-Host ""
