# 🚀 Complete MLflow Production Setup

## ✅ What's Created

### 1. Production Pipeline (`mlflow_production_pipeline.py`)
- Trains all 3 models (GB, LSTM, Anomaly)
- Tracks experiments with full metrics
- Registers models to MLflow
- Promotes to Staging → Production
- Complete end-to-end workflow

### 2. Hyperparameter Tuning (`run_mlflow_experiments.py`)
- Runs multiple experiments
- Tests different hyperparameters
- Finds best model automatically
- Compares results in MLflow UI

### 3. Load Production Models (`load_production_models.py`)
- Loads models from Production stage
- Ready for inference
- Simple API for deployment

## 🎯 Complete Workflow

### Step 1: Start MLflow Server
```bash
python start_mlflow.py
```
Access at: http://localhost:5000

### Step 2: Run Production Pipeline
```bash
python mlflow_production_pipeline.py
```

This will:
- ✅ Train Gradient Boosting model
- ✅ Train LSTM model  
- ✅ Train Anomaly Detector
- ✅ Log all metrics and parameters
- ✅ Register models to MLflow
- ✅ Promote to Staging
- ✅ Promote to Production

### Step 3: Run Hyperparameter Experiments (Optional)
```bash
python run_mlflow_experiments.py
```

This will:
- ✅ Test 4 different hyperparameter combinations
- ✅ Track all experiments
- ✅ Find best model
- ✅ Compare in MLflow UI

### Step 4: Load Production Models
```bash
python load_production_models.py
```

This will:
- ✅ Load all production models
- ✅ Ready for inference
- ✅ Can be used in API

## 📊 What You'll See in MLflow UI

### Experiments Tab
- **smartstock-production** - Main production pipeline
- **smartstock-hyperparameter-tuning** - Hyperparameter experiments

### Models Tab
- **gradient_boosting_forecaster** - Short-term forecasting (1-7 days)
- **lstm_forecaster** - Long-term forecasting (30-365 days)
- **anomaly_detector** - Stockout/surge detection

### Each Model Shows
- Version history
- Stages (None → Staging → Production)
- Metrics (MAE, MAPE, RMSE)
- Parameters
- Artifacts

## 🎯 Model Lifecycle

```
Training → Registered → Staging → Production
```

1. **Training**: Model is trained and logged
2. **Registered**: Model is registered to MLflow
3. **Staging**: Model is promoted to staging for validation
4. **Production**: Model is promoted to production for deployment

## 📈 Metrics Tracked

### Gradient Boosting
- Train MAE, MAPE, RMSE
- Validation MAE, MAPE, RMSE
- Test MAE, MAPE, RMSE
- Training duration
- Feature count

### LSTM
- Train MAE, MAPE
- Validation MAE, MAPE
- Test MAE, MAPE
- Training duration
- Sequence length

### Anomaly Detector
- Accuracy
- Anomaly rate
- Training duration

## 🔍 Compare Models

In MLflow UI:
1. Go to Experiments
2. Select multiple runs
3. Click "Compare"
4. View side-by-side metrics
5. See parameter differences

## 🚀 Deploy to Production

### Option 1: Load from MLflow
```python
from smartstock_ai.mlops.mlflow_tracker import MLflowTracker

tracker = MLflowTracker()
model = tracker.load_model("models:/gradient_boosting_forecaster/Production")
predictions = model.predict(X)
```

### Option 2: Use in API
```python
# In your API startup
gb_model = tracker.load_model("models:/gradient_boosting_forecaster/Production")
lstm_model = tracker.load_model("models:/lstm_forecaster/Production")
anomaly_model = tracker.load_model("models:/anomaly_detector/Production")

# In prediction endpoint
@app.post("/predict")
def predict(data):
    return gb_model.predict(data)
```

## 📊 Production Monitoring

### Track Model Performance
```python
with tracker.start_run(run_name="production_monitoring"):
    # Log production metrics
    tracker.log_metrics({
        'production_mae': actual_mae,
        'production_mape': actual_mape,
        'prediction_count': count
    })
```

### Retrain When Needed
```python
# Check if retraining needed
if production_mae > threshold:
    # Run production pipeline again
    python mlflow_production_pipeline.py
```

## ✅ Verification Checklist

- [ ] MLflow server running (http://localhost:5000)
- [ ] Production pipeline executed
- [ ] 3 models registered
- [ ] Models in Production stage
- [ ] Experiments visible in UI
- [ ] Can load production models
- [ ] Metrics tracked correctly

## 🎉 Complete!

You now have:
- ✅ Full MLflow production setup
- ✅ 3 models trained and registered
- ✅ Models in Production stage
- ✅ Experiment tracking
- ✅ Hyperparameter tuning
- ✅ Model comparison
- ✅ Production deployment ready

**Access MLflow UI**: http://localhost:5000

**Next**: Deploy models in your API or run batch predictions!
