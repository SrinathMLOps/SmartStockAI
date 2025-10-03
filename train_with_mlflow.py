"""
Example: Train models with MLflow tracking.
"""
import pandas as pd
from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster
from smartstock_ai.data.loader import DataLoader
from smartstock_ai.data.features import FeatureEngineer
from smartstock_ai.mlops.mlflow_tracker import MLflowTracker, track_training_run

# Initialize MLflow
tracker = MLflowTracker(
    experiment_name="smartstock-demand-forecasting",
    tracking_uri="http://localhost:5000"  # Or Azure ML workspace URI
)

# Load data
loader = DataLoader()
df = loader.load_data()

# Feature engineering
engineer = FeatureEngineer()
df_features = engineer.transform(df)

# Train Gradient Boosting model
print("Training Gradient Boosting model with MLflow tracking...")
gb_model = GradientBoostingForecaster(model_type='xgboost')

# Train and get results
results = gb_model.train(df_features, validation_split=0.2)

# Track with MLflow
track_training_run(
    tracker=tracker,
    model_name="gradient_boosting_forecaster",
    model=gb_model.model,
    params={
        'model_type': 'xgboost',
        'n_estimators': 100,
        'max_depth': 6,
        'learning_rate': 0.1
    },
    metrics={
        'val_mae': results['validation_metrics']['mae'],
        'val_mape': results['validation_metrics']['mape'],
        'val_rmse': results['validation_metrics']['rmse'],
        'train_mae': results['train_metrics']['mae']
    }
)

print(f"Model tracked in MLflow experiment: smartstock-demand-forecasting")
print(f"View at: http://localhost:5000")
