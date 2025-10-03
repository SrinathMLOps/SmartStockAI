"""
Run multiple experiments with different hyperparameters.
"""
import pandas as pd
from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster
from smartstock_ai.data.loader import DataLoader
from smartstock_ai.data.features import FeatureEngineer
from smartstock_ai.mlops.mlflow_tracker import MLflowTracker
from datetime import datetime

print("="*60)
print("Running MLflow Hyperparameter Experiments")
print("="*60)

# Initialize
tracker = MLflowTracker(
    experiment_name="smartstock-hyperparameter-tuning",
    tracking_uri="http://localhost:5000"
)

# Load data
loader = DataLoader()
df = loader.load_data()
engineer = FeatureEngineer()
df_features = engineer.transform(df)

# Hyperparameter grid
experiments = [
    {'n_estimators': 50, 'max_depth': 3, 'learning_rate': 0.05},
    {'n_estimators': 100, 'max_depth': 6, 'learning_rate': 0.1},
    {'n_estimators': 200, 'max_depth': 9, 'learning_rate': 0.2},
    {'n_estimators': 150, 'max_depth': 6, 'learning_rate': 0.15},
]

best_mae = float('inf')
best_params = None

print(f"\nRunning {len(experiments)} experiments...")
print("-" * 60)

for i, params in enumerate(experiments, 1):
    print(f"\n[Experiment {i}/{len(experiments)}]")
    print(f"Params: {params}")
    
    with tracker.start_run(run_name=f"exp_{i}_{datetime.now().strftime('%H%M%S')}"):
        # Train model
        model = GradientBoostingForecaster(model_type='xgboost')
        model.xgb_params.update(params)
        
        results = model.train(df_features, validation_split=0.2)
        
        # Log everything
        tracker.log_params(params)
        tracker.log_metrics({
            'val_mae': results['validation_metrics']['mae'],
            'val_mape': results['validation_metrics']['mape'],
            'val_rmse': results['validation_metrics']['rmse']
        })
        
        mae = results['validation_metrics']['mae']
        print(f"  MAE: {mae:.2f}")
        
        if mae < best_mae:
            best_mae = mae
            best_params = params
            print(f"  ✓ New best model!")

print("\n" + "="*60)
print("EXPERIMENTS COMPLETE")
print("="*60)
print(f"\nBest parameters: {best_params}")
print(f"Best MAE: {best_mae:.2f}")
print(f"\nView results: http://localhost:5000")
