# MLflow Integration Guide

## ✅ What's Implemented

MLflow is now integrated for:
- **Experiment Tracking** - Log parameters, metrics, and artifacts
- **Model Registry** - Version and manage models
- **Model Deployment** - Load models from registry

## 🚀 Quick Start

### 1. Start MLflow Server
```bash
python start_mlflow.py
```

Access UI at: http://localhost:5000

### 2. Train with MLflow Tracking
```bash
python train_with_mlflow.py
```

### 3. View Experiments
Open http://localhost:5000 to see:
- Training runs
- Metrics (MAE, MAPE, RMSE)
- Parameters
- Model artifacts

## 📊 Features

### Experiment Tracking
```python
from smartstock_ai.mlops.mlflow_tracker import MLflowTracker

tracker = MLflowTracker(experiment_name="my-experiment")

with tracker.start_run(run_name="training-run-1"):
    tracker.log_params({"learning_rate": 0.1, "n_estimators": 100})
    tracker.log_metrics({"mae": 5.2, "mape": 0.03})
    tracker.log_model(model, "model", registered_model_name="my-model")
```

### Model Registry
```python
# Register model
tracker.register_model(
    model_uri="runs:/run-id/model",
    name="gradient_boosting_forecaster",
    tags={"version": "v1.0", "environment": "production"}
)

# Transition to production
tracker.transition_model_stage(
    name="gradient_boosting_forecaster",
    version=1,
    stage="Production"
)

# Load production model
model = tracker.load_model("models:/gradient_boosting_forecaster/Production")
```

### Load Latest Model
```python
# Get latest production model
version = tracker.get_latest_model_version(
    name="gradient_boosting_forecaster",
    stage="Production"
)

# Load it
model = tracker.load_model(f"models:/gradient_boosting_forecaster/{version.version}")
```

## 🔧 Azure ML Integration

### Connect to Azure ML Workspace
```python
tracker = MLflowTracker(
    experiment_name="smartstock-forecasting",
    tracking_uri="azureml://subscriptions/<subscription-id>/resourceGroups/<rg>/providers/Microsoft.MachineLearningServices/workspaces/<workspace>"
)
```

### Environment Variables
```bash
# Set Azure ML workspace URI
export MLFLOW_TRACKING_URI="azureml://..."

# Or in .env file
MLFLOW_TRACKING_URI=azureml://...
```

## 📈 What Gets Tracked

### Parameters
- Model type (xgboost, lightgbm, lstm)
- Hyperparameters (n_estimators, learning_rate, etc.)
- Feature engineering settings
- Training configuration

### Metrics
- MAE (Mean Absolute Error)
- MAPE (Mean Absolute Percentage Error)
- RMSE (Root Mean Squared Error)
- R² Score
- Training duration
- Validation accuracy

### Artifacts
- Trained model files
- Feature importance plots
- Training logs
- Model metadata

## 🎯 Model Lifecycle

1. **Development** → Train and log experiments
2. **Staging** → Promote best model to staging
3. **Production** → Deploy to production after validation
4. **Archived** → Archive old versions

```python
# Promote to staging
tracker.transition_model_stage("my-model", version=2, stage="Staging")

# After validation, promote to production
tracker.transition_model_stage("my-model", version=2, stage="Production")

# Archive old version
tracker.transition_model_stage("my-model", version=1, stage="Archived")
```

## 📊 MLflow UI Features

### Experiments View
- Compare runs side-by-side
- Filter by metrics
- Sort by performance
- Visualize metric trends

### Models View
- See all registered models
- View model versions
- Check deployment stages
- Download model artifacts

### Runs View
- See all training runs
- View parameters and metrics
- Download artifacts
- Compare runs

## 🔍 Query Models

```python
from mlflow.tracking import MlflowClient

client = MlflowClient()

# Search models
models = client.search_registered_models()

# Get model versions
versions = client.search_model_versions("name='my-model'")

# Get latest production model
latest = client.get_latest_versions("my-model", stages=["Production"])
```

## 🚀 Deployment

### Load Model in API
```python
from smartstock_ai.mlops.mlflow_tracker import MLflowTracker

tracker = MLflowTracker()
model = tracker.load_model("models:/gradient_boosting_forecaster/Production")

# Use in predictions
predictions = model.predict(X)
```

### Auto-reload on Model Update
```python
import time

def get_production_model():
    tracker = MLflowTracker()
    return tracker.load_model("models:/my-model/Production")

# Reload every hour
while True:
    model = get_production_model()
    # Use model...
    time.sleep(3600)
```

## 📝 Best Practices

1. **Consistent Naming** - Use clear experiment and model names
2. **Tag Everything** - Add tags for version, environment, owner
3. **Log All Metrics** - Track both training and validation metrics
4. **Version Models** - Always register models with versions
5. **Use Stages** - Follow Dev → Staging → Production flow
6. **Clean Up** - Archive old models regularly

## ✅ Verification

Check MLflow is working:
```bash
# Start server
python start_mlflow.py

# Train model (in another terminal)
python train_with_mlflow.py

# Open browser
# http://localhost:5000

# You should see:
# - Experiment: smartstock-demand-forecasting
# - Run with metrics (MAE, MAPE, RMSE)
# - Registered model: gradient_boosting_forecaster
```

## 🎉 Complete!

MLflow is now fully integrated with SmartStockAI for:
- ✅ Experiment tracking
- ✅ Model versioning
- ✅ Model registry
- ✅ Production deployment
- ✅ Azure ML integration ready

**Access MLflow UI**: http://localhost:5000
