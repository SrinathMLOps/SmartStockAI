# Deploy Root Endpoint Fix to Azure
Write-Host "Deploying root endpoint fix to Azure..." -ForegroundColor Cyan

$ACR_NAME = "smartstockai"
$IMAGE_NAME = "smartstock-ai"
$APP_NAME = "smartstock-ai-app"
$RESOURCE_GROUP = "smartstock-ai-rg"

# Step 1: Build new image with unique tag
$TAG = "v$(Get-Date -Format 'yyyyMMddHHmmss')"
Write-Host "Building Docker image with tag: $TAG" -ForegroundColor Yellow

docker build -f Dockerfile.azure -t "$IMAGE_NAME`:$TAG" .

if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed!" -ForegroundColor Red
    exit 1
}

# Step 2: Tag for ACR
docker tag "$IMAGE_NAME`:$TAG" "$ACR_NAME.azurecr.io/$IMAGE_NAME`:$TAG"

# Step 3: Login to ACR
Write-Host "Logging into Azure Container Registry..." -ForegroundColor Yellow
az acr login --name $ACR_NAME

if ($LASTEXITCODE -ne 0) {
    Write-Host "ACR login failed!" -ForegroundColor Red
    exit 1
}

# Step 4: Push image
Write-Host "Pushing image to ACR..." -ForegroundColor Yellow
docker push "$ACR_NAME.azurecr.io/$IMAGE_NAME`:$TAG"

if ($LASTEXITCODE -ne 0) {
    Write-Host "Push failed!" -ForegroundColor Red
    exit 1
}

# Step 5: Update Container App with new image
Write-Host "Updating Container App..." -ForegroundColor Yellow
$imageUrl = "$ACR_NAME.azurecr.io/$IMAGE_NAME`:$TAG"
az containerapp update `
    --name $APP_NAME `
    --resource-group $RESOURCE_GROUP `
    --image $imageUrl

if ($LASTEXITCODE -ne 0) {
    Write-Host "Update failed!" -ForegroundColor Red
    exit 1
}

Write-Host "`nWaiting 60 seconds for deployment..." -ForegroundColor Yellow
Start-Sleep -Seconds 60

# Step 6: Test the root endpoint
Write-Host "`nTesting root endpoint..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "https://smartstock-ai-app.mangoforest-5635e3d4.ukwest.azurecontainerapps.io/" -UseBasicParsing
    Write-Host "Success! Root endpoint is now working:" -ForegroundColor Green
    Write-Host $response.Content -ForegroundColor White
} catch {
    Write-Host "Root endpoint still not responding. May need more time." -ForegroundColor Yellow
}

Write-Host "`nDeployment complete!" -ForegroundColor Green
Write-Host "Your application URL: https://smartstock-ai-app.mangoforest-5635e3d4.ukwest.azurecontainerapps.io" -ForegroundColor Cyan
