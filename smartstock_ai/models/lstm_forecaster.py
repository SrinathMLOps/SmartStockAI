"""
LSTM model for seasonal demand forecasting (30-365 days)
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from datetime import datetime, timedelta
import os

# Deep learning libraries
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    HAS_TENSORFLOW = True
except ImportError:
    HAS_TENSORFLOW = False
    # Fallback imports for basic functionality
    import warnings
    warnings.warn("TensorFlow not available. LSTM model will use simplified approach.")

from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error

from smartstock_ai.data.models import SKUForecast, ModelMetrics, ForecastType
from config.config import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LSTMForecaster:
    """LSTM model for seasonal demand forecasting"""
    
    def __init__(self, sequence_length: int = 60, forecast_horizon: int = 30):
        """
        Initialize the LSTM forecaster
        
        Args:
            sequence_length: Number of past days to use for prediction
            forecast_horizon: Number of days to forecast ahead
        """
        self.sequence_length = sequence_length
        self.forecast_horizon = forecast_horizon
        self.model = None
        self.scaler = MinMaxScaler()
        self.feature_scaler = StandardScaler()
        self.model_metrics = None
        self.is_trained = False
        
        # Model architecture parameters
        self.lstm_units = [64, 32]
        self.dropout_rate = 0.2
        self.learning_rate = 0.001
        self.batch_size = 32
        self.epochs = 100
        
        if not HAS_TENSORFLOW:
            logger.warning("TensorFlow not available. Using simplified forecasting approach.")
    
    def prepare_sequences(self, df: pd.DataFrame, target_column: str = 'Order_Demand',
                         feature_columns: List[str] = None) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Prepare time series sequences for LSTM training
        
        Args:
            df: Input dataframe sorted by date
            target_column: Target variable column name
            feature_columns: Additional feature columns to include
            
        Returns:
            Tuple of (X_sequences, y_sequences, feature_sequences)
        """
        if feature_columns is None:
            feature_columns = ['month', 'day_of_week', 'is_weekend', 'quarter']
        
        # Sort by date to ensure proper sequence order
        df_sorted = df.sort_values('Date').copy()
        
        # Scale target variable
        target_values = df_sorted[target_column].values.reshape(-1, 1)
        target_scaled = self.scaler.fit_transform(target_values)
        
        # Scale features if available
        feature_values = None
        if feature_columns and all(col in df_sorted.columns for col in feature_columns):
            feature_values = df_sorted[feature_columns].values
            feature_values = self.feature_scaler.fit_transform(feature_values)
        
        # Create sequences
        X_sequences = []
        y_sequences = []
        feature_sequences = []
        
        for i in range(self.sequence_length, len(target_scaled) - self.forecast_horizon + 1):
            # Input sequence (past values)
            X_sequences.append(target_scaled[i-self.sequence_length:i, 0])
            
            # Output sequence (future values)
            y_sequences.append(target_scaled[i:i+self.forecast_horizon, 0])
            
            # Feature sequence (if available)
            if feature_values is not None:
                feature_sequences.append(feature_values[i-self.sequence_length:i])
        
        X_sequences = np.array(X_sequences)
        y_sequences = np.array(y_sequences)
        feature_sequences = np.array(feature_sequences) if feature_sequences else None
        
        logger.info(f"Created {len(X_sequences)} sequences of length {self.sequence_length}")
        logger.info(f"Target shape: {X_sequences.shape}, Output shape: {y_sequences.shape}")
        
        return X_sequences, y_sequences, feature_sequences
    
    def build_model(self, input_shape: Tuple[int, ...], feature_shape: Optional[Tuple[int, ...]] = None) -> None:
        """
        Build LSTM model architecture
        
        Args:
            input_shape: Shape of input sequences
            feature_shape: Shape of feature sequences (optional)
        """
        if not HAS_TENSORFLOW:
            logger.warning("Cannot build LSTM model without TensorFlow")
            return
        
        # Main sequence input
        sequence_input = keras.Input(shape=input_shape, name='sequence_input')
        
        # LSTM layers
        x = layers.LSTM(self.lstm_units[0], return_sequences=True, dropout=self.dropout_rate)(sequence_input)
        x = layers.LSTM(self.lstm_units[1], dropout=self.dropout_rate)(x)
        
        # Feature input (optional)
        if feature_shape is not None:
            feature_input = keras.Input(shape=feature_shape, name='feature_input')
            feature_dense = layers.Dense(16, activation='relu')(feature_input)
            feature_flat = layers.Flatten()(feature_dense)
            
            # Combine sequence and feature representations
            combined = layers.concatenate([x, feature_flat])
            x = layers.Dense(64, activation='relu')(combined)
            inputs = [sequence_input, feature_input]
        else:
            inputs = sequence_input
        
        # Output layers
        x = layers.Dense(32, activation='relu')(x)
        x = layers.Dropout(self.dropout_rate)(x)
        output = layers.Dense(self.forecast_horizon, activation='linear')(x)
        
        # Create model
        self.model = keras.Model(inputs=inputs, outputs=output)
        
        # Compile model
        optimizer = keras.optimizers.Adam(learning_rate=self.learning_rate)
        self.model.compile(
            optimizer=optimizer,
            loss='mse',
            metrics=['mae']
        )
        
        logger.info("LSTM model architecture built successfully")
        logger.info(f"Model summary: {self.model.count_params()} parameters")
    
    def train(self, df: pd.DataFrame, target_column: str = 'Order_Demand',
              validation_split: float = 0.2, feature_columns: List[str] = None) -> Dict[str, Any]:
        """
        Train the LSTM model
        
        Args:
            df: Training dataframe
            target_column: Target variable column name
            validation_split: Fraction of data for validation
            feature_columns: Additional feature columns
            
        Returns:
            Training results dictionary
        """
        logger.info("Training LSTM model for seasonal forecasting...")
        
        if not HAS_TENSORFLOW:
            return self._train_fallback_model(df, target_column, validation_split)
        
        # Prepare sequences
        X_seq, y_seq, feature_seq = self.prepare_sequences(df, target_column, feature_columns)
        
        # Split data
        split_idx = int(len(X_seq) * (1 - validation_split))
        
        X_train = X_seq[:split_idx]
        X_val = X_seq[split_idx:]
        y_train = y_seq[:split_idx]
        y_val = y_seq[split_idx:]
        
        train_inputs = [X_train]
        val_inputs = [X_val]
        
        if feature_seq is not None:
            feature_train = feature_seq[:split_idx]
            feature_val = feature_seq[split_idx:]
            train_inputs.append(feature_train)
            val_inputs.append(feature_val)
        
        # Build model
        input_shape = (self.sequence_length,)
        feature_shape = (self.sequence_length, feature_seq.shape[-1]) if feature_seq is not None else None
        self.build_model(input_shape, feature_shape)
        
        # Callbacks
        callbacks = [
            EarlyStopping(patience=10, restore_best_weights=True),
            ReduceLROnPlateau(patience=5, factor=0.5, min_lr=1e-6)
        ]
        
        # Train model
        start_time = datetime.now()
        
        history = self.model.fit(
            train_inputs, y_train,
            validation_data=(val_inputs, y_val),
            epochs=self.epochs,
            batch_size=self.batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        training_duration = (datetime.now() - start_time).total_seconds() / 60
        
        # Evaluate model
        train_pred = self.model.predict(train_inputs)
        val_pred = self.model.predict(val_inputs)
        
        # Calculate metrics (use first forecast step for evaluation)
        train_metrics = self._calculate_metrics(
            self.scaler.inverse_transform(y_train[:, 0].reshape(-1, 1)).flatten(),
            self.scaler.inverse_transform(train_pred[:, 0].reshape(-1, 1)).flatten()
        )
        
        val_metrics = self._calculate_metrics(
            self.scaler.inverse_transform(y_val[:, 0].reshape(-1, 1)).flatten(),
            self.scaler.inverse_transform(val_pred[:, 0].reshape(-1, 1)).flatten()
        )
        
        # Store model metrics
        self.model_metrics = ModelMetrics(
            model_id=f"lstm_seasonal_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            model_type=ForecastType.SEASONAL,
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
            'training_history': {
                'loss': history.history['loss'],
                'val_loss': history.history['val_loss'],
                'mae': history.history['mae'],
                'val_mae': history.history['val_mae']
            }
        }
        
        logger.info(f"Training completed in {training_duration:.2f} minutes")
        logger.info(f"Validation MAE: {val_metrics['mae']:.2f}")
        logger.info(f"Validation MAPE: {val_metrics['mape']:.2%}")
        
        return results   
 
    def _train_fallback_model(self, df: pd.DataFrame, target_column: str, validation_split: float) -> Dict[str, Any]:
        """
        Fallback training method when TensorFlow is not available
        Uses simple seasonal decomposition and linear regression
        """
        logger.info("Using fallback seasonal forecasting method...")
        
        from sklearn.linear_model import LinearRegression
        from sklearn.preprocessing import PolynomialFeatures
        
        # Simple seasonal features
        df_features = df.copy()
        df_features['Date'] = pd.to_datetime(df_features['Date'])
        df_features = df_features.sort_values('Date')
        
        # Create seasonal features
        df_features['day_of_year'] = df_features['Date'].dt.dayofyear
        df_features['month'] = df_features['Date'].dt.month
        df_features['quarter'] = df_features['Date'].dt.quarter
        df_features['year'] = df_features['Date'].dt.year
        
        # Cyclical encoding for seasonality
        df_features['month_sin'] = np.sin(2 * np.pi * df_features['month'] / 12)
        df_features['month_cos'] = np.cos(2 * np.pi * df_features['month'] / 12)
        df_features['day_of_year_sin'] = np.sin(2 * np.pi * df_features['day_of_year'] / 365)
        df_features['day_of_year_cos'] = np.cos(2 * np.pi * df_features['day_of_year'] / 365)
        
        # Trend feature
        df_features['trend'] = range(len(df_features))
        
        # Select features
        feature_cols = ['month_sin', 'month_cos', 'day_of_year_sin', 'day_of_year_cos', 'trend', 'year']
        X = df_features[feature_cols].values
        y = df_features[target_column].values
        
        # Add polynomial features for non-linear patterns
        poly = PolynomialFeatures(degree=2, include_bias=False)
        X_poly = poly.fit_transform(X)
        
        # Split data
        split_idx = int(len(X_poly) * (1 - validation_split))
        X_train, X_val = X_poly[:split_idx], X_poly[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        # Train model
        start_time = datetime.now()
        self.model = LinearRegression()
        self.model.fit(X_train, y_train)
        training_duration = (datetime.now() - start_time).total_seconds() / 60
        
        # Evaluate
        train_pred = self.model.predict(X_train)
        val_pred = self.model.predict(X_val)
        
        train_metrics = self._calculate_metrics(y_train, train_pred)
        val_metrics = self._calculate_metrics(y_val, val_pred)
        
        # Store model info
        self.model_metrics = ModelMetrics(
            model_id=f"seasonal_fallback_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            model_type=ForecastType.SEASONAL,
            accuracy_score=val_metrics['r2_score'],
            mae=val_metrics['mae'],
            mape=val_metrics['mape'],
            rmse=val_metrics['rmse'],
            training_cost=0.0,
            inference_cost=0.0,
            training_duration_minutes=training_duration
        )
        
        self.is_trained = True
        self.poly_features = poly  # Store for prediction
        self.feature_cols = feature_cols
        
        return {
            'model_id': self.model_metrics.model_id,
            'training_duration_minutes': training_duration,
            'train_metrics': train_metrics,
            'validation_metrics': val_metrics,
            'model_type': 'fallback_seasonal'
        }
    
    def predict(self, df: pd.DataFrame, forecast_days: int = 30) -> List[SKUForecast]:
        """
        Make seasonal forecasts
        
        Args:
            df: Input dataframe
            forecast_days: Number of days to forecast
            
        Returns:
            List of SKUForecast objects
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        if not HAS_TENSORFLOW or not hasattr(self.model, 'predict'):
            return self._predict_fallback(df, forecast_days)
        
        # Prepare sequences for LSTM prediction
        X_seq, _, feature_seq = self.prepare_sequences(df)
        
        if len(X_seq) == 0:
            logger.warning("Not enough data to create sequences for prediction")
            return []
        
        # Use the last sequence for prediction
        last_sequence = X_seq[-1:] 
        inputs = [last_sequence]
        
        if feature_seq is not None:
            last_features = feature_seq[-1:]
            inputs.append(last_features)
        
        # Make prediction
        prediction_scaled = self.model.predict(inputs)
        prediction = self.scaler.inverse_transform(prediction_scaled.reshape(-1, 1)).flatten()
        
        # Create forecast objects
        forecasts = []
        last_date = pd.to_datetime(df['Date'].max())
        
        for i, pred_value in enumerate(prediction[:forecast_days]):
            forecast_date = last_date + timedelta(days=i+1)
            
            # Use the last row's metadata
            last_row = df.iloc[-1]
            
            forecast = SKUForecast(
                sku_id=str(last_row['Product_Code']),
                warehouse_id=str(last_row['Warehouse']),
                forecast_date=forecast_date,
                predicted_demand=max(0, float(pred_value)),
                confidence_score=0.75,  # Default confidence for LSTM
                model_version=self.model_metrics.model_id if self.model_metrics else "unknown",
                forecast_type=ForecastType.SEASONAL
            )
            forecasts.append(forecast)
        
        logger.info(f"Generated {len(forecasts)} seasonal forecasts")
        
        return forecasts
    
    def _predict_fallback(self, df: pd.DataFrame, forecast_days: int) -> List[SKUForecast]:
        """Fallback prediction method"""
        df_features = df.copy()
        df_features['Date'] = pd.to_datetime(df_features['Date'])
        
        # Get the last date and create future dates
        last_date = df_features['Date'].max()
        future_dates = [last_date + timedelta(days=i+1) for i in range(forecast_days)]
        
        forecasts = []
        last_row = df_features.iloc[-1]
        
        for future_date in future_dates:
            # Create features for future date
            features = {
                'month_sin': np.sin(2 * np.pi * future_date.month / 12),
                'month_cos': np.cos(2 * np.pi * future_date.month / 12),
                'day_of_year_sin': np.sin(2 * np.pi * future_date.dayofyear / 365),
                'day_of_year_cos': np.cos(2 * np.pi * future_date.dayofyear / 365),
                'trend': len(df_features) + len(forecasts),
                'year': future_date.year
            }
            
            # Create feature vector
            X_future = np.array([[features[col] for col in self.feature_cols]])
            X_future_poly = self.poly_features.transform(X_future)
            
            # Make prediction
            pred_value = self.model.predict(X_future_poly)[0]
            
            forecast = SKUForecast(
                sku_id=str(last_row['Product_Code']),
                warehouse_id=str(last_row['Warehouse']),
                forecast_date=future_date,
                predicted_demand=max(0, float(pred_value)),
                confidence_score=0.70,  # Lower confidence for fallback
                model_version=self.model_metrics.model_id if self.model_metrics else "unknown",
                forecast_type=ForecastType.SEASONAL
            )
            forecasts.append(forecast)
        
        return forecasts
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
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
            'mape': mape,
            'r2_score': max(0, r2_score)
        }
    
    def save_model(self, filepath: str) -> None:
        """Save the trained model"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        if HAS_TENSORFLOW and hasattr(self.model, 'save'):
            # Save TensorFlow model
            model_dir = filepath.replace('.h5', '')
            self.model.save(model_dir)
            
            # Save additional components
            import pickle
            components = {
                'scaler': self.scaler,
                'feature_scaler': self.feature_scaler,
                'model_metrics': self.model_metrics,
                'sequence_length': self.sequence_length,
                'forecast_horizon': self.forecast_horizon,
                'is_trained': self.is_trained
            }
            
            with open(f"{model_dir}/components.pkl", 'wb') as f:
                pickle.dump(components, f)
        else:
            # Save fallback model
            import pickle
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'feature_scaler': self.feature_scaler,
                'model_metrics': self.model_metrics,
                'sequence_length': self.sequence_length,
                'forecast_horizon': self.forecast_horizon,
                'is_trained': self.is_trained,
                'poly_features': getattr(self, 'poly_features', None),
                'feature_cols': getattr(self, 'feature_cols', None)
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
        
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """Load a trained model"""
        if HAS_TENSORFLOW and os.path.isdir(filepath):
            # Load TensorFlow model
            self.model = keras.models.load_model(filepath)
            
            # Load additional components
            import pickle
            with open(f"{filepath}/components.pkl", 'rb') as f:
                components = pickle.load(f)
            
            self.scaler = components['scaler']
            self.feature_scaler = components['feature_scaler']
            self.model_metrics = components['model_metrics']
            self.sequence_length = components['sequence_length']
            self.forecast_horizon = components['forecast_horizon']
            self.is_trained = components['is_trained']
        else:
            # Load fallback model
            import pickle
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_scaler = model_data['feature_scaler']
            self.model_metrics = model_data['model_metrics']
            self.sequence_length = model_data['sequence_length']
            self.forecast_horizon = model_data['forecast_horizon']
            self.is_trained = model_data['is_trained']
            self.poly_features = model_data.get('poly_features')
            self.feature_cols = model_data.get('feature_cols')
        
        logger.info(f"Model loaded from {filepath}")
    
    def evaluate_seasonal_patterns(self, df: pd.DataFrame, target_column: str = 'Order_Demand') -> Dict[str, Any]:
        """
        Evaluate seasonal patterns in the data
        
        Args:
            df: Input dataframe
            target_column: Target variable column name
            
        Returns:
            Dictionary with seasonal analysis results
        """
        df_analysis = df.copy()
        df_analysis['Date'] = pd.to_datetime(df_analysis['Date'])
        df_analysis = df_analysis.sort_values('Date')
        
        # Monthly patterns
        monthly_avg = df_analysis.groupby(df_analysis['Date'].dt.month)[target_column].mean()
        monthly_std = df_analysis.groupby(df_analysis['Date'].dt.month)[target_column].std()
        
        # Quarterly patterns
        quarterly_avg = df_analysis.groupby(df_analysis['Date'].dt.quarter)[target_column].mean()
        
        # Day of week patterns
        dow_avg = df_analysis.groupby(df_analysis['Date'].dt.dayofweek)[target_column].mean()
        
        # Yearly trends
        yearly_avg = df_analysis.groupby(df_analysis['Date'].dt.year)[target_column].mean()
        
        # Calculate seasonality strength
        overall_mean = df_analysis[target_column].mean()
        monthly_variation = (monthly_avg.max() - monthly_avg.min()) / overall_mean
        quarterly_variation = (quarterly_avg.max() - quarterly_avg.min()) / overall_mean
        
        results = {
            'monthly_patterns': {
                'averages': monthly_avg.to_dict(),
                'std_deviations': monthly_std.to_dict(),
                'variation_coefficient': monthly_variation
            },
            'quarterly_patterns': {
                'averages': quarterly_avg.to_dict(),
                'variation_coefficient': quarterly_variation
            },
            'day_of_week_patterns': dow_avg.to_dict(),
            'yearly_trends': yearly_avg.to_dict(),
            'seasonality_strength': {
                'monthly': monthly_variation,
                'quarterly': quarterly_variation,
                'is_highly_seasonal': monthly_variation > 0.3 or quarterly_variation > 0.2
            }
        }
        
        logger.info(f"Seasonal analysis completed. Monthly variation: {monthly_variation:.2%}")
        
        return results