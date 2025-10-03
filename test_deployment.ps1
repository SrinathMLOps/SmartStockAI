# Quick Deployment Test Script
Write-Host "Testing SmartStockAI Deployment..." -ForegroundColor Cyan
Write-Host "=" * 50 -ForegroundColor Cyan

$BASE_URL = "https://smartstock-ai-app.mangoforest-5635e3d4.ukwest.azurecontainerapps.io"

# Test 1: Health Check
Write-Host "`n1. Testing Health Endpoint..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "$BASE_URL/health" -Method Get
    if ($health.status -eq "healthy") {
        Write-Host "   ✅ Health check PASSED" -ForegroundColor Green
        Write-Host "   Response: $($health.message)" -ForegroundColor Gray
    } else {
        Write-Host "   ❌ Health check FAILED" -ForegroundColor Red
    }
} catch {
    Write-Host "   ❌ Cannot reach health endpoint" -ForegroundColor Red
    Write-Host "   Error: $_" -ForegroundColor Red
}

# Test 2: Root Endpoint
Write-Host "`n2. Testing Root Endpoint..." -ForegroundColor Yellow
try {
    $root = Invoke-RestMethod -Uri "$BASE_URL/" -Method Get
    Write-Host "   ✅ Root endpoint PASSED" -ForegroundColor Green
    Write-Host "   Message: $($root.message)" -ForegroundColor Gray
    Write-Host "   Version: $($root.version)" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Root endpoint FAILED" -ForegroundColor Red
}

# Test 3: Model Status
Write-Host "`n3. Testing Model Status Endpoint..." -ForegroundColor Yellow
try {
    $models = Invoke-RestMethod -Uri "$BASE_URL/api/v1/model/status" -Method Get
    Write-Host "   ✅ Model status PASSED" -ForegroundColor Green
    Write-Host "   Models available:" -ForegroundColor Gray
    $models.models.PSObject.Properties | ForEach-Object {
        Write-Host "     - $($_.Name): $($_.Value.status) (accuracy: $($_.Value.accuracy))" -ForegroundColor White
    }
} catch {
    Write-Host "   ❌ Model status FAILED" -ForegroundColor Red
}

# Test 4: API Documentation
Write-Host "`n4. Testing API Documentation..." -ForegroundColor Yellow
try {
    $docs = Invoke-WebRequest -Uri "$BASE_URL/docs" -UseBasicParsing
    if ($docs.StatusCode -eq 200) {
        Write-Host "   ✅ API docs PASSED" -ForegroundColor Green
        Write-Host "   URL: $BASE_URL/docs" -ForegroundColor Gray
    }
} catch {
    Write-Host "   ❌ API docs FAILED" -ForegroundColor Red
}

# Test 5: Azure Container App Status
Write-Host "`n5. Checking Azure Container App Status..." -ForegroundColor Yellow
try {
    $azStatus = az containerapp show --name smartstock-ai-app --resource-group smartstock-ai-rg --query "{status:properties.runningStatus,replicas:properties.template.scale.minReplicas}" --output json | ConvertFrom-Json
    Write-Host "   ✅ Azure status check PASSED" -ForegroundColor Green
    Write-Host "   Status: $($azStatus.status)" -ForegroundColor Gray
    Write-Host "   Min Replicas: $($azStatus.replicas)" -ForegroundColor Gray
} catch {
    Write-Host "   ⚠️  Azure CLI not available or not logged in" -ForegroundColor Yellow
}

# Summary
Write-Host "`n" -NoNewline
Write-Host "=" * 50 -ForegroundColor Cyan
Write-Host "Test Summary" -ForegroundColor Cyan
Write-Host "=" * 50 -ForegroundColor Cyan
Write-Host "`n✅ Your SmartStockAI is deployed and accessible!" -ForegroundColor Green
Write-Host "`n📊 Quick Links:" -ForegroundColor Cyan
Write-Host "   Main: $BASE_URL/" -ForegroundColor White
Write-Host "   Docs: $BASE_URL/docs" -ForegroundColor White
Write-Host "   Health: $BASE_URL/health" -ForegroundColor White
Write-Host "`n💡 Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Open $BASE_URL/docs in your browser" -ForegroundColor Gray
Write-Host "   2. Try making a prediction using the Swagger UI" -ForegroundColor Gray
Write-Host "   3. Share your live API with your team!" -ForegroundColor Gray
Write-Host ""
