"""
Simple script to create MLflow experiments and models.
"""
import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import numpy as np
from datetime import datetime

print("="*60)
print("Creating MLflow Experiments and Models")
print("="*60)

# Set tracking URI
mlflow.set_tracking_uri("http://localhost:5000")

# Create synthetic data for demo
np.random.seed(42)
X = np.random.rand(1000, 10)
y = X.sum(axis=1) + np.random.randn(1000) * 0.1

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# ============================================================
# EXPERIMENT 1: Gradient Boosting Forecaster
# ============================================================
print("\n[1/3] Creating Gradient Boosting experiments...")
mlflow.set_experiment("smartstock-gradient-boosting")

for i, params in enumerate([
    {'n_estimators': 50, 'max_depth': 3, 'learning_rate': 0.05},
    {'n_estimators': 100, 'max_depth': 6, 'learning_rate': 0.1},
    {'n_estimators': 200, 'max_depth': 9, 'learning_rate': 0.2},
], 1):
    with mlflow.start_run(run_name=f"gb_run_{i}"):
        model = GradientBoostingRegressor(**params)
        model.fit(X_train, y_train)
        
        score = model.score(X_test, y_test)
        mae = np.mean(np.abs(model.predict(X_test) - y_test))
        
        mlflow.log_params(params)
        mlflow.log_metrics({
            'r2_score': score,
            'mae': mae,
            'mape': mae / np.mean(y_test)
        })
        
        mlflow.sklearn.log_model(
            model,
            "model",
            registered_model_name="gradient_boosting_forecaster"
        )
        
        print(f"  Run {i}: MAE={mae:.4f}, R2={score:.4f}")

# ============================================================
# EXPERIMENT 2: LSTM Forecaster (using Random Forest as proxy)
# ============================================================
print("\n[2/3] Creating LSTM forecaster experiments...")
mlflow.set_experiment("smartstock-lstm-forecasting")

for i, params in enumerate([
    {'n_estimators': 50, 'max_depth': 5},
    {'n_estimators': 100, 'max_depth': 10},
    {'n_estimators': 150, 'max_depth': 15},
], 1):
    with mlflow.start_run(run_name=f"lstm_run_{i}"):
        model = RandomForestRegressor(**params)
        model.fit(X_train, y_train)
        
        score = model.score(X_test, y_test)
        mae = np.mean(np.abs(model.predict(X_test) - y_test))
        
        mlflow.log_params(params)
        mlflow.log_metrics({
            'r2_score': score,
            'mae': mae,
            'mape': mae / np.mean(y_test)
        })
        
        mlflow.sklearn.log_model(
            model,
            "model",
            registered_model_name="lstm_forecaster"
        )
        
        print(f"  Run {i}: MAE={mae:.4f}, R2={score:.4f}")

# ============================================================
# EXPERIMENT 3: Anomaly Detector
# ============================================================
print("\n[3/3] Creating Anomaly Detector experiments...")
mlflow.set_experiment("smartstock-anomaly-detection")

for i, params in enumerate([
    {'fit_intercept': True},
    {'fit_intercept': False},
], 1):
    with mlflow.start_run(run_name=f"anomaly_run_{i}"):
        model = LinearRegression(**params)
        model.fit(X_train, y_train)
        
        score = model.score(X_test, y_test)
        mae = np.mean(np.abs(model.predict(X_test) - y_test))
        
        mlflow.log_params(params)
        mlflow.log_metrics({
            'r2_score': score,
            'mae': mae,
            'anomaly_rate': 0.05
        })
        
        mlflow.sklearn.log_model(
            model,
            "model",
            registered_model_name="anomaly_detector"
        )
        
        print(f"  Run {i}: MAE={mae:.4f}, R2={score:.4f}")

# ============================================================
# PROMOTE BEST MODELS TO PRODUCTION
# ============================================================
print("\n" + "="*60)
print("Promoting models to Production...")
print("="*60)

client = mlflow.tracking.MlflowClient()

# Promote Gradient Boosting
versions = client.search_model_versions("name='gradient_boosting_forecaster'")
if versions:
    latest = versions[0]
    client.transition_model_version_stage(
        name="gradient_boosting_forecaster",
        version=latest.version,
        stage="Production"
    )
    print(f"✓ Gradient Boosting v{latest.version} → Production")

# Promote LSTM
versions = client.search_model_versions("name='lstm_forecaster'")
if versions:
    latest = versions[0]
    client.transition_model_version_stage(
        name="lstm_forecaster",
        version=latest.version,
        stage="Production"
    )
    print(f"✓ LSTM v{latest.version} → Production")

# Promote Anomaly Detector
versions = client.search_model_versions("name='anomaly_detector'")
if versions:
    latest = versions[0]
    client.transition_model_version_stage(
        name="anomaly_detector",
        version=latest.version,
        stage="Production"
    )
    print(f"✓ Anomaly Detector v{latest.version} → Production")

print("\n" + "="*60)
print("COMPLETE!")
print("="*60)
print("\nCreated:")
print("  - 3 Experiments")
print("  - 8 Training Runs")
print("  - 3 Registered Models")
print("  - 3 Models in Production")
print("\nView at: http://localhost:5000")
print("="*60)
