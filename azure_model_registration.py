"""
Azure ML Model Registration Script for SmartStockAI
"""
from azureml.core import Workspace, Model, Environment
from azureml.core.model import InferenceConfig
import joblib
import pickle
import os
import json

def create_workspace_config():
    """Create Azure ML workspace configuration"""
    config = {
        "subscription_id": os.getenv("AZURE_SUBSCRIPTION_ID", "your-subscription-id"),
        "resource_group": os.getenv("AZURE_RESOURCE_GROUP", "smartstock-ai-rg"),
        "workspace_name": os.getenv("AZURE_ML_WORKSPACE", "smartstock-ml-workspace")
    }
    
    with open(".azureml/config.json", "w") as f:
        json.dump(config, f, indent=2)
    
    print("✅ Azure ML workspace config created")

def register_models():
    """Register all SmartStockAI models in Azure ML"""
    try:
        # Create workspace config if it doesn't exist
        os.makedirs(".azureml", exist_ok=True)
        create_workspace_config()
        
        # Connect to workspace
        ws = Workspace.from_config()
        print(f"✅ Connected to workspace: {ws.name}")
        
        # Register Gradient Boosting Model
        if os.path.exists("models/sklearn_short_term_model.joblib"):
            gb_model = Model.register(
                workspace=ws,
                model_path="models/sklearn_short_term_model.joblib",
                model_name="smartstock-gradient-boosting",
                tags={
                    "type": "gradient_boosting", 
                    "accuracy": "0.85",
                    "framework": "scikit-learn",
                    "version": "1.0"
                },
                description="Gradient Boosting model for short-term demand forecasting",
                model_framework="ScikitLearn"
            )
            print(f"✅ Registered Gradient Boosting model: {gb_model.name} v{gb_model.version}")
        
        # Register LSTM Model
        if os.path.exists("models/lstm_seasonal_model.pkl"):
            lstm_model = Model.register(
                workspace=ws,
                model_path="models/lstm_seasonal_model.pkl",
                model_name="smartstock-lstm",
                tags={
                    "type": "lstm", 
                    "accuracy": "0.78",
                    "framework": "tensorflow",
                    "version": "1.0"
                },
                description="LSTM model for seasonal demand patterns",
                model_framework="TensorFlow"
            )
            print(f"✅ Registered LSTM model: {lstm_model.name} v{lstm_model.version}")
        
        # Register Anomaly Detection Model
        if os.path.exists("models/anomaly_detector.pkl"):
            anomaly_model = Model.register(
                workspace=ws,
                model_path="models/anomaly_detector.pkl",
                model_name="smartstock-anomaly-detector",
                tags={
                    "type": "anomaly_detection", 
                    "accuracy": "0.92",
                    "framework": "scikit-learn",
                    "version": "1.0"
                },
                description="Isolation Forest model for anomaly detection",
                model_framework="ScikitLearn"
            )
            print(f"✅ Registered Anomaly Detection model: {anomaly_model.name} v{anomaly_model.version}")
        
        print("\n🎉 All models registered successfully in Azure ML!")
        
        # List all registered models
        models = Model.list(ws)
        smartstock_models = [m for m in models if 'smartstock' in m.name.lower()]
        
        print(f"\n📊 SmartStockAI Models in Registry ({len(smartstock_models)}):")
        for model in smartstock_models:
            print(f"   - {model.name} v{model.version} ({model.tags.get('accuracy', 'N/A')} accuracy)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error registering models: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_inference_config():
    """Create inference configuration for model deployment"""
    try:
        # Create environment
        env = Environment(name="smartstock-env")
        env.python.conda_dependencies.add_pip_package("fastapi")
        env.python.conda_dependencies.add_pip_package("uvicorn")
        env.python.conda_dependencies.add_pip_package("scikit-learn")
        env.python.conda_dependencies.add_pip_package("pandas")
        env.python.conda_dependencies.add_pip_package("numpy")
        
        # Create inference config
        inference_config = InferenceConfig(
            entry_script="score.py",
            environment=env
        )
        
        print("✅ Inference configuration created")
        return inference_config
        
    except Exception as e:
        print(f"❌ Error creating inference config: {e}")
        return None

def main():
    """Main function to register models"""
    print("🚀 Azure ML Model Registration for SmartStockAI")
    print("=" * 60)
    
    # Check if models exist
    model_files = [
        "models/sklearn_short_term_model.joblib",
        "models/lstm_seasonal_model.pkl",
        "models/anomaly_detector.pkl"
    ]
    
    missing_models = [f for f in model_files if not os.path.exists(f)]
    
    if missing_models:
        print("⚠️ Missing model files:")
        for model in missing_models:
            print(f"   - {model}")
        print("\n💡 Run 'python fix_models.py' to train missing models")
        return False
    
    # Register models
    success = register_models()
    
    if success:
        print("\n🎯 Next Steps:")
        print("1. Deploy models using Azure Container Apps")
        print("2. Set up monitoring and alerting")
        print("3. Configure CI/CD pipeline")
        print("4. Test production endpoints")
    
    return success

if __name__ == "__main__":
    main()