# Register Models Using Azure CLI (Alternative Method)
# This bypasses the SDK storage issue

Write-Host "Registering SmartStockAI Models in Azure ML" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan

$WORKSPACE = "smartstock-ml-workspace"
$RESOURCE_GROUP = "smartstock-ai-rg"

# Register Gradient Boosting Model
Write-Host "`n1. Registering Gradient Boosting Model..." -ForegroundColor Yellow
az ml model create `
    --name smartstock-gradient-boosting `
    --version 1 `
    --path models/sklearn_short_term_model.joblib `
    --type custom_model `
    --workspace-name $WORKSPACE `
    --resource-group $RESOURCE_GROUP `
    --description "Gradient Boosting model for short-term demand forecasting"

if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ Gradient Boosting model registered" -ForegroundColor Green
} else {
    Write-Host "   ❌ Failed to register Gradient Boosting model" -ForegroundColor Red
}

# Register LSTM Model
Write-Host "`n2. Registering LSTM Model..." -ForegroundColor Yellow
az ml model create `
    --name smartstock-lstm `
    --version 1 `
    --path models/lstm_seasonal_model.pkl `
    --type custom_model `
    --workspace-name $WORKSPACE `
    --resource-group $RESOURCE_GROUP `
    --description "LSTM model for seasonal demand patterns"

if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ LSTM model registered" -ForegroundColor Green
} else {
    Write-Host "   ❌ Failed to register LSTM model" -ForegroundColor Red
}

# Register Anomaly Detection Model
Write-Host "`n3. Registering Anomaly Detection Model..." -ForegroundColor Yellow
az ml model create `
    --name smartstock-anomaly-detector `
    --version 1 `
    --path models/anomaly_detector.pkl `
    --type custom_model `
    --workspace-name $WORKSPACE `
    --resource-group $RESOURCE_GROUP `
    --description "Isolation Forest model for anomaly detection"

if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ Anomaly Detection model registered" -ForegroundColor Green
} else {
    Write-Host "   ❌ Failed to register Anomaly Detection model" -ForegroundColor Red
}

# List all registered models
Write-Host "`n4. Listing Registered Models..." -ForegroundColor Yellow
az ml model list `
    --workspace-name $WORKSPACE `
    --resource-group $RESOURCE_GROUP `
    --output table

Write-Host "`n✅ Model registration complete!" -ForegroundColor Green
Write-Host "`n📊 Next Steps:" -ForegroundColor Cyan
Write-Host "  1. View models in Azure ML Studio" -ForegroundColor White
Write-Host "  2. Add model tags and metadata" -ForegroundColor White
Write-Host "  3. Set up MLflow tracking" -ForegroundColor White
Write-Host ""
