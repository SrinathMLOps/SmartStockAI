"""
MLflow integration for experiment tracking and model registry.
"""
import mlflow
import mlflow.sklearn
import mlflow.pytorch
from typing import Dict, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class MLflowTracker:
    """MLflow experiment tracking and model registry."""
    
    def __init__(self, experiment_name: str = "smartstock-ai", tracking_uri: Optional[str] = None):
        """Initialize MLflow tracker."""
        self.experiment_name = experiment_name
        
        if tracking_uri:
            mlflow.set_tracking_uri(tracking_uri)
        
        mlflow.set_experiment(experiment_name)
        logger.info(f"MLflow experiment: {experiment_name}")
    
    def start_run(self, run_name: str, tags: Optional[Dict[str, str]] = None):
        """Start MLflow run."""
        return mlflow.start_run(run_name=run_name, tags=tags or {})
    
    def log_params(self, params: Dict[str, Any]):
        """Log parameters."""
        mlflow.log_params(params)
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """Log metrics."""
        mlflow.log_metrics(metrics, step=step)
    
    def log_model(self, model, artifact_path: str, registered_model_name: Optional[str] = None):
        """Log model to MLflow."""
        mlflow.sklearn.log_model(
            model,
            artifact_path=artifact_path,
            registered_model_name=registered_model_name
        )
    
    def log_artifact(self, local_path: str, artifact_path: Optional[str] = None):
        """Log artifact."""
        mlflow.log_artifact(local_path, artifact_path)
    
    def end_run(self):
        """End MLflow run."""
        mlflow.end_run()
    
    def register_model(self, model_uri: str, name: str, tags: Optional[Dict[str, str]] = None):
        """Register model to MLflow Model Registry."""
        result = mlflow.register_model(model_uri, name)
        
        if tags:
            client = mlflow.tracking.MlflowClient()
            for key, value in tags.items():
                client.set_model_version_tag(name, result.version, key, value)
        
        logger.info(f"Registered model: {name} version {result.version}")
        return result
    
    def transition_model_stage(self, name: str, version: int, stage: str):
        """Transition model to stage (Staging/Production/Archived)."""
        client = mlflow.tracking.MlflowClient()
        client.transition_model_version_stage(
            name=name,
            version=version,
            stage=stage
        )
        logger.info(f"Transitioned {name} v{version} to {stage}")
    
    def load_model(self, model_uri: str):
        """Load model from MLflow."""
        return mlflow.sklearn.load_model(model_uri)
    
    def get_latest_model_version(self, name: str, stage: Optional[str] = None):
        """Get latest model version."""
        client = mlflow.tracking.MlflowClient()
        
        if stage:
            versions = client.get_latest_versions(name, stages=[stage])
        else:
            versions = client.search_model_versions(f"name='{name}'")
        
        if versions:
            return versions[0]
        return None


def track_training_run(tracker: MLflowTracker, model_name: str, model, 
                       params: Dict, metrics: Dict, artifacts: Optional[Dict] = None):
    """Complete training run tracking."""
    with tracker.start_run(run_name=f"{model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
        # Log parameters
        tracker.log_params(params)
        
        # Log metrics
        tracker.log_metrics(metrics)
        
        # Log model
        tracker.log_model(
            model,
            artifact_path="model",
            registered_model_name=model_name
        )
        
        # Log artifacts
        if artifacts:
            for path, artifact_path in artifacts.items():
                tracker.log_artifact(path, artifact_path)
        
        logger.info(f"Training run tracked: {model_name}")
