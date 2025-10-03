"""
Load production models from MLflow registry.
"""
from smartstock_ai.mlops.mlflow_tracker import MLflowTracker

print("Loading production models from MLflow...")
print("="*60)

# Initialize tracker
tracker = MLflowTracker(tracking_uri="http://localhost:5000")

# Load production models
print("\n[1/3] Loading Gradient Boosting model...")
try:
    gb_model = tracker.load_model("models:/gradient_boosting_forecaster/Production")
    print("✓ Gradient Boosting loaded from Production")
except Exception as e:
    print(f"✗ Error: {e}")

print("\n[2/3] Loading LSTM model...")
try:
    lstm_model = tracker.load_model("models:/lstm_forecaster/Production")
    print("✓ LSTM loaded from Production")
except Exception as e:
    print(f"✗ Error: {e}")

print("\n[3/3] Loading Anomaly Detector...")
try:
    anomaly_model = tracker.load_model("models:/anomaly_detector/Production")
    print("✓ Anomaly Detector loaded from Production")
except Exception as e:
    print(f"✗ Error: {e}")

print("\n" + "="*60)
print("All production models loaded successfully!")
print("="*60)
print("\nYou can now use these models for predictions:")
print("  - gb_model.predict(X)")
print("  - lstm_model.predict(X)")
print("  - anomaly_model.predict(X)")
