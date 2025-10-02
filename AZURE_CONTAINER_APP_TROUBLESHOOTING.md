# Azure Container App Troubleshooting Guide

## Current Issue: Startup Probe Failures

### Problem Summary
- **Container App**: `smartstock-ai-app`
- **Status**: Running but 0 replicas
- **Error**: "Probe of StartUp failed with status code: 1" (500+ failures)
- **Image**: `smartstockai.azurecr.io/smartstock-ai:latest` ✅ Exists
- **Resources**: 1 CPU, 2Gi Memory ✅ Adequate

### Root Cause Analysis

The startup probe is failing, which means:
1. The container starts but the application doesn't respond on port 8000
2. No health check endpoint is configured or responding
3. The application may be crashing during startup

### Environment Variables Configured
```json
{
  "azuremlworkforce": "smartstock-ml-workspace",
  "azurerecourcegroup": "smartstock-ai-rg",
  "PORT": "8000"
}
```

**Note**: There are typos in the environment variable names:
- `azuremlworkforce` should be `AZURE_ML_WORKSPACE`
- `azurerecourcegroup` should be `AZURE_RESOURCE_GROUP`

## Solutions

### Solution 1: Fix Environment Variables (Recommended)

The environment variables have incorrect names. Update them:

```bash
az containerapp update \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --set-env-vars \
    AZURE_ML_WORKSPACE=smartstock-ml-workspace \
    AZURE_RESOURCE_GROUP=smartstock-ai-rg \
    PORT=8000
```

### Solution 2: Remove Startup Probe (Temporary Fix)

If the app doesn't have a health endpoint, disable the startup probe:

```bash
az containerapp update \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --remove-all-probes
```

### Solution 3: Add Proper Health Check to Dockerfile

Update `Dockerfile.azure` to include a health check:

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1
```

### Solution 4: Check Application Logs (When Replica Starts)

Once a replica is running:

```bash
az containerapp logs show \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --type console \
  --tail 100
```

### Solution 5: Rebuild and Push Correct Image

Ensure the Docker image is built correctly:

```bash
# Build with correct configuration
docker build -f Dockerfile.azure -t smartstock-ai:latest .

# Tag for Azure
docker tag smartstock-ai:latest smartstockai.azurecr.io/smartstock-ai:latest

# Login to ACR
az acr login --name smartstockai

# Push to registry
docker push smartstockai.azurecr.io/smartstock-ai:latest

# Restart the container app to pull new image
az containerapp revision restart \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --revision smartstock-ai-app--mrl0o0e
```

## Quick Fix Commands

### 1. Fix Environment Variables and Restart
```bash
az containerapp update \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --set-env-vars \
    AZURE_ML_WORKSPACE=smartstock-ml-workspace \
    AZURE_RESOURCE_GROUP=smartstock-ai-rg \
    PORT=8000

az containerapp revision restart \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --revision smartstock-ai-app--mrl0o0e
```

### 2. Check Status After Fix
```bash
# Wait 30 seconds for restart
Start-Sleep -Seconds 30

# Check replica count
az containerapp revision show \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --revision smartstock-ai-app--mrl0o0e \
  --query "{name:name,active:properties.active,replicas:properties.replicas}" \
  --output table

# Check logs
az containerapp logs show \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --type system \
  --tail 20
```

### 3. Get Application URL
```bash
az containerapp show \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --query "properties.configuration.ingress.fqdn" \
  --output tsv
```

## Verification Steps

After applying fixes:

1. ✅ Check replica count is > 0
2. ✅ Check system logs show no probe failures
3. ✅ Access the application URL
4. ✅ Test health endpoint: `https://your-app-url/health`
5. ✅ Test API docs: `https://your-app-url/docs`

## Common Issues and Fixes

### Issue: "Could not find a replica"
**Cause**: No running replicas due to startup failures
**Fix**: Apply Solution 1 or 2 above

### Issue: "Probe of StartUp failed"
**Cause**: Application not responding on expected port or health endpoint missing
**Fix**: 
- Verify PORT environment variable is set correctly
- Ensure application listens on 0.0.0.0:8000 (not localhost)
- Add health check endpoint to your FastAPI app

### Issue: Image pull errors
**Cause**: Registry authentication issues
**Fix**:
```bash
az containerapp registry set \
  --name smartstock-ai-app \
  --resource-group smartstock-ai-rg \
  --server smartstockai.azurecr.io \
  --username <admin-username> \
  --password <admin-password>
```

## Next Steps

1. Run the quick fix commands above
2. Monitor the logs for 2-3 minutes
3. Once replicas are running, test the endpoints
4. If issues persist, check the Dockerfile.azure configuration
