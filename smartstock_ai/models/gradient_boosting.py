"""
Gradient Boosting model for short-term demand forecasting (1-7 days)
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from datetime import datetime, timedelta
try:
    import joblib
except ImportError:
    import pickle as joblib
import os

# ML libraries
try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

try:
    import lightgbm as lgb
    HAS_LIGHTGBM = True
except ImportError:
    HAS_LIGHTGBM = False

from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.model_selection import train_test_split, TimeSeriesSplit, GridSearchCV
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.preprocessing import LabelEncoder
import pickle

from smartstock_ai.data.models import SKUForecast, ModelMetrics, ForecastType
from config.config import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GradientBoostingForecaster:
    """Gradient Boosting model for short-term demand forecasting"""
    
    def __init__(self, model_type: str = 'xgboost'):
        """
        Initialize the forecaster
        
        Args:
            model_type: 'xgboost' or 'lightgbm'
        """
        self.model_type = model_type
        self.model = None
        self.feature_columns = []
        self.label_encoders = {}
        self.model_metrics = None
        self.is_trained = False
        
        # Model parameters
        self.xgb_params = {
            'objective': 'reg:squarederror',
            'n_estimators': 100,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42
        }
        
        self.lgb_params = {
            'objective': 'regression',
            'n_estimators': 100,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42,
            'verbose': -1
        }
    
    def prepare_features(self, df: pd.DataFrame, target_column: str = 'Order_Demand') -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare features for training/prediction
        
        Args:
            df: Input dataframe with engineered features
            target_column: Target variable column name
            
        Returns:
            Tuple of (features_df, target_series)
        """
        # Make a copy to avoid modifying original data
        df_prep = df.copy()
        
        # Handle categorical variables
        categorical_columns = ['Product_Code', 'Warehouse', 'Product_Category']
        
        for col in categorical_columns:
            if col in df_prep.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    df_prep[f'{col}_encoded'] = self.label_encoders[col].fit_transform(df_prep[col].astype(str))
                else:
                    # Transform using existing encoder, handle unseen labels
                    try:
                        df_prep[f'{col}_encoded'] = self.label_encoders[col].transform(df_prep[col].astype(str))
                    except ValueError:
                        # Handle unseen labels by assigning them to a default value (0)
                        known_labels = set(self.label_encoders[col].classes_)
                        df_prep[f'{col}_temp'] = df_prep[col].astype(str).apply(
                            lambda x: x if x in known_labels else self.label_encoders[col].classes_[0]
                        )
                        df_prep[f'{col}_encoded'] = self.label_encoders[col].transform(df_prep[f'{col}_temp'])
                        df_prep.drop(f'{col}_temp', axis=1, inplace=True)
        
        # Select feature columns (exclude metadata and target)
        exclude_columns = ['Product_Code', 'Warehouse', 'Product_Category', 'Date', target_column]
        feature_columns = [col for col in df_prep.columns if col not in exclude_columns]
        
        # Store feature columns for later use
        if not self.feature_columns:
            self.feature_columns = feature_columns
        
        # Prepare features and target
        X = df_prep[feature_columns].copy()
        y = df_prep[target_column].copy() if target_column in df_prep.columns else None
        
        # Handle missing values
        X = X.fillna(0)
        
        logger.info(f"Prepared {len(feature_columns)} features for {len(X)} samples")
        
        return X, y
    
    def train(self, df: pd.DataFrame, target_column: str = 'Order_Demand', 
              validation_split: float = 0.2, hyperparameter_tuning: bool = False) -> Dict[str, Any]:
        """
        Train the gradient boosting model
        
        Args:
            df: Training dataframe with engineered features
            target_column: Target variable column name
            validation_split: Fraction of data for validation
            hyperparameter_tuning: Whether to perform hyperparameter tuning
            
        Returns:
            Training results dictionary
        """
        logger.info(f"Training {self.model_type} model for short-term forecasting...")
        
        # Prepare features
        X, y = self.prepare_features(df, target_column)
        
        # Split data (time-aware split for time series)
        # Sort by date if available
        if 'Date' in df.columns:
            df_sorted = df.sort_values('Date')
            split_idx = int(len(df_sorted) * (1 - validation_split))
            
            X_train = X.iloc[:split_idx]
            X_val = X.iloc[split_idx:]
            y_train = y.iloc[:split_idx]
            y_val = y.iloc[split_idx:]
        else:
            X_train, X_val, y_train, y_val = train_test_split(
                X, y, test_size=validation_split, random_state=42
            )
        
        logger.info(f"Training set: {len(X_train)} samples, Validation set: {len(X_val)} samples")
        
        # Initialize model
        if self.model_type == 'xgboost':
            if not HAS_XGBOOST:
                logger.warning("XGBoost not available, falling back to sklearn GradientBoostingRegressor")
                self.model = GradientBoostingRegressor(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42)
            else:
                if hyperparameter_tuning:
                    self.model = self._tune_xgboost_hyperparameters(X_train, y_train, X_val, y_val)
                else:
                    self.model = xgb.XGBRegressor(**self.xgb_params)
        elif self.model_type == 'lightgbm':
            if not HAS_LIGHTGBM:
                logger.warning("LightGBM not available, falling back to RandomForestRegressor")
                self.model = RandomForestRegressor(n_estimators=100, max_depth=6, random_state=42)
            else:
                if hyperparameter_tuning:
                    self.model = self._tune_lightgbm_hyperparameters(X_train, y_train, X_val, y_val)
                else:
                    self.model = lgb.LGBMRegressor(**self.lgb_params)
        elif self.model_type == 'sklearn':
            self.model = GradientBoostingRegressor(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42)
        else:
            raise ValueError(f"Unsupported model type: {self.model_type}")
        
        # Train model
        start_time = datetime.now()
        
        if self.model_type == 'xgboost' and HAS_XGBOOST:
            try:
                self.model.fit(
                    X_train, y_train,
                    eval_set=[(X_val, y_val)],
                    early_stopping_rounds=10,
                    verbose=False
                )
            except TypeError:
                # Fallback for older XGBoost versions
                self.model.fit(X_train, y_train)
        elif self.model_type == 'lightgbm' and HAS_LIGHTGBM:
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                callbacks=[lgb.early_stopping(10), lgb.log_evaluation(0)]
            )
        else:
            # Fallback to sklearn models
            self.model.fit(X_train, y_train)
        
        training_duration = (datetime.now() - start_time).total_seconds() / 60
        
        # Evaluate model
        train_pred = self.model.predict(X_train)
        val_pred = self.model.predict(X_val)
        
        # Calculate metrics
        train_metrics = self._calculate_metrics(y_train, train_pred)
        val_metrics = self._calculate_metrics(y_val, val_pred)
        
        # Store model metrics
        self.model_metrics = ModelMetrics(
            model_id=f"{self.model_type}_short_term_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            model_type=ForecastType.SHORT_TERM,
            accuracy_score=val_metrics['r2_score'],
            mae=val_metrics['mae'],
            mape=val_metrics['mape'],
            rmse=val_metrics['rmse'],
            training_cost=0.0,  # Placeholder
            inference_cost=0.0,  # Placeholder
            training_duration_minutes=training_duration
        )
        
        self.is_trained = True
        
        # Prepare results
        results = {
            'model_id': self.model_metrics.model_id,
            'training_duration_minutes': training_duration,
            'train_metrics': train_metrics,
            'validation_metrics': val_metrics,
            'feature_importance': self.get_feature_importance(),
            'model_params': self.model.get_params()
        }
        
        logger.info(f"Training completed in {training_duration:.2f} minutes")
        logger.info(f"Validation MAE: {val_metrics['mae']:.2f}")
        logger.info(f"Validation MAPE: {val_metrics['mape']:.2%}")
        
        return results    

    def predict(self, df: pd.DataFrame, return_confidence: bool = True) -> List[SKUForecast]:
        """
        Make predictions using the trained model
        
        Args:
            df: Input dataframe with features
            return_confidence: Whether to calculate confidence scores
            
        Returns:
            List of SKUForecast objects
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Prepare features
        X, _ = self.prepare_features(df)
        
        # Make predictions
        predictions = self.model.predict(X)
        
        # Calculate confidence scores (using prediction variance from tree ensemble)
        if return_confidence and hasattr(self.model, 'predict'):
            confidence_scores = self._calculate_confidence_scores(X, predictions)
        else:
            confidence_scores = [0.75] * len(predictions)  # Default confidence
        
        # Create forecast objects
        forecasts = []
        for i, (_, row) in enumerate(df.iterrows()):
            forecast = SKUForecast(
                sku_id=str(row['Product_Code']),
                warehouse_id=str(row['Warehouse']),
                forecast_date=row['Date'] + timedelta(days=1),  # Next day forecast
                predicted_demand=max(0, float(predictions[i])),  # Ensure non-negative
                confidence_score=float(confidence_scores[i]),
                model_version=self.model_metrics.model_id if self.model_metrics else "unknown",
                forecast_type=ForecastType.SHORT_TERM
            )
            forecasts.append(forecast)
        
        logger.info(f"Generated {len(forecasts)} forecasts")
        
        return forecasts
    
    def _calculate_metrics(self, y_true: pd.Series, y_pred: np.ndarray) -> Dict[str, float]:
        """Calculate evaluation metrics"""
        mae = mean_absolute_error(y_true, y_pred)
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        
        # MAPE with handling for zero values
        mape = np.mean(np.abs((y_true - y_pred) / np.maximum(y_true, 1)))
        
        # R² score
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        r2_score = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
        
        return {
            'mae': mae,
            'mse': mse,
            'rmse': rmse,
            'mape': mape,  # Already in decimal
            'r2_score': max(0, r2_score)  # Ensure non-negative for accuracy
        }
    
    def _calculate_confidence_scores(self, X: pd.DataFrame, predictions: np.ndarray) -> List[float]:
        """
        Calculate confidence scores based on prediction uncertainty
        
        Args:
            X: Feature matrix
            predictions: Model predictions
            
        Returns:
            List of confidence scores between 0 and 1
        """
        # Simplified confidence based on prediction magnitude and feature importance
        if hasattr(self.model, 'feature_importances_'):
            feature_importance = self.model.feature_importances_
            weighted_features = np.dot(X, feature_importance)
            confidence_scores = 1 / (1 + np.std(weighted_features) / (np.mean(weighted_features) + 1e-8))
        else:
            # Fallback confidence calculation
            pred_variance = np.var(predictions)
            confidence_scores = 1 / (1 + pred_variance / (np.mean(predictions) + 1e-8))
        
        # Ensure confidence scores are between 0 and 1
        confidence_scores = np.clip(confidence_scores, 0.1, 0.95)
        
        if isinstance(confidence_scores, (int, float)):
            return [confidence_scores] * len(predictions)
        else:
            return confidence_scores.tolist() if hasattr(confidence_scores, 'tolist') else list(confidence_scores)
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from trained model"""
        if not self.is_trained:
            return {}
        
        importance_scores = self.model.feature_importances_
        feature_importance = dict(zip(self.feature_columns, importance_scores))
        
        # Sort by importance
        feature_importance = dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True))
        
        return feature_importance
    
    def _tune_xgboost_hyperparameters(self, X_train: pd.DataFrame, y_train: pd.Series,
                                     X_val: pd.DataFrame, y_val: pd.Series):
        """Tune XGBoost hyperparameters using grid search"""
        logger.info("Tuning XGBoost hyperparameters...")
        
        param_grid = {
            'n_estimators': [50, 100, 200],
            'max_depth': [3, 6, 9],
            'learning_rate': [0.05, 0.1, 0.2],
            'subsample': [0.8, 0.9, 1.0]
        }
        
        if HAS_XGBOOST:
            xgb_model = xgb.XGBRegressor(random_state=42)
        else:
            xgb_model = GradientBoostingRegressor(random_state=42)
        
        # Use TimeSeriesSplit for cross-validation
        tscv = TimeSeriesSplit(n_splits=3)
        
        grid_search = GridSearchCV(
            xgb_model, param_grid, cv=tscv, scoring='neg_mean_absolute_error',
            n_jobs=-1, verbose=1
        )
        
        grid_search.fit(X_train, y_train)
        
        logger.info(f"Best XGBoost parameters: {grid_search.best_params_}")
        
        return grid_search.best_estimator_
    
    def _tune_lightgbm_hyperparameters(self, X_train: pd.DataFrame, y_train: pd.Series,
                                      X_val: pd.DataFrame, y_val: pd.Series):
        """Tune LightGBM hyperparameters using grid search"""
        logger.info("Tuning LightGBM hyperparameters...")
        
        param_grid = {
            'n_estimators': [50, 100, 200],
            'max_depth': [3, 6, 9],
            'learning_rate': [0.05, 0.1, 0.2],
            'subsample': [0.8, 0.9, 1.0]
        }
        
        if HAS_LIGHTGBM:
            lgb_model = lgb.LGBMRegressor(random_state=42, verbose=-1)
        else:
            lgb_model = RandomForestRegressor(random_state=42)
        
        # Use TimeSeriesSplit for cross-validation
        tscv = TimeSeriesSplit(n_splits=3)
        
        grid_search = GridSearchCV(
            lgb_model, param_grid, cv=tscv, scoring='neg_mean_absolute_error',
            n_jobs=-1, verbose=1
        )
        
        grid_search.fit(X_train, y_train)
        
        logger.info(f"Best LightGBM parameters: {grid_search.best_params_}")
        
        return grid_search.best_estimator_
    
    def save_model(self, filepath: str) -> None:
        """Save the trained model to disk"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'model_type': self.model_type,
            'feature_columns': self.feature_columns,
            'label_encoders': self.label_encoders,
            'model_metrics': self.model_metrics,
            'is_trained': self.is_trained
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """Load a trained model from disk"""
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.model_type = model_data['model_type']
        self.feature_columns = model_data['feature_columns']
        self.label_encoders = model_data['label_encoders']
        self.model_metrics = model_data['model_metrics']
        self.is_trained = model_data['is_trained']
        
        logger.info(f"Model loaded from {filepath}")
    
    def evaluate_on_test_set(self, df_test: pd.DataFrame, target_column: str = 'Order_Demand') -> Dict[str, Any]:
        """
        Evaluate model performance on test set
        
        Args:
            df_test: Test dataframe
            target_column: Target variable column name
            
        Returns:
            Evaluation results dictionary
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        # Prepare features
        X_test, y_test = self.prepare_features(df_test, target_column)
        
        # Make predictions
        y_pred = self.model.predict(X_test)
        
        # Calculate metrics
        test_metrics = self._calculate_metrics(y_test, y_pred)
        
        # Additional analysis
        results = {
            'test_metrics': test_metrics,
            'prediction_stats': {
                'mean_prediction': float(np.mean(y_pred)),
                'std_prediction': float(np.std(y_pred)),
                'min_prediction': float(np.min(y_pred)),
                'max_prediction': float(np.max(y_pred))
            },
            'actual_stats': {
                'mean_actual': float(np.mean(y_test)),
                'std_actual': float(np.std(y_test)),
                'min_actual': float(np.min(y_test)),
                'max_actual': float(np.max(y_test))
            }
        }
        
        logger.info(f"Test evaluation completed - MAE: {test_metrics['mae']:.2f}, MAPE: {test_metrics['mape']:.2%}")
        
        return results