"""
Anomaly detection model for stockout and surge alerts
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from datetime import datetime, timedelta

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from sklearn.metrics import classification_report

from smartstock_ai.data.models import StockAlert, AlertLevel, DataModelFactory
from config.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Anomaly detection for demand patterns and stock alerts"""
    
    def __init__(self, contamination: float = 0.1):
        """
        Initialize anomaly detector
        
        Args:
            contamination: Expected proportion of anomalies in data
        """
        self.contamination = contamination
        self.isolation_forest = None
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.is_trained = False
        
        # Thresholds for different alert types
        self.stockout_threshold = 0.1  # 10% of normal demand
        self.surge_threshold = 3.0     # 300% of normal demand
        self.confidence_threshold = 0.7
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for anomaly detection"""
        df_features = df.copy()
        df_features['Date'] = pd.to_datetime(df_features['Date'])
        df_features = df_features.sort_values(['Product_Code', 'Warehouse', 'Date'])
        
        # Rolling statistics for anomaly detection (simplified approach)
        for window in [7, 14, 30]:
            df_features[f'demand_rolling_mean_{window}'] = (
                df_features['Order_Demand'].rolling(window=window, min_periods=1).mean()
            )
            df_features[f'demand_rolling_std_{window}'] = (
                df_features['Order_Demand'].rolling(window=window, min_periods=1).std()
            )
        
        # Lag features (simplified)
        for lag in [1, 7]:
            df_features[f'demand_lag_{lag}'] = df_features['Order_Demand'].shift(lag)
        
        # Z-score (how many standard deviations from mean)
        df_features['demand_zscore'] = (
            (df_features['Order_Demand'] - df_features['demand_rolling_mean_30']) / 
            (df_features['demand_rolling_std_30'] + 1e-8)
        )
        
        # Demand ratio (current vs historical average)
        df_features['demand_ratio'] = (
            df_features['Order_Demand'] / (df_features['demand_rolling_mean_30'] + 1e-8)
        )
        
        # Time features
        df_features['day_of_week'] = df_features['Date'].dt.dayofweek
        df_features['month'] = df_features['Date'].dt.month
        df_features['is_weekend'] = (df_features['day_of_week'] >= 5).astype(int)
        
        logger.info("Prepared features for anomaly detection")
        return df_features
    
    def train(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Train anomaly detection model"""
        logger.info("Training anomaly detection model...")
        
        # Prepare features
        df_features = self.prepare_features(df)
        
        # Select feature columns for anomaly detection
        self.feature_columns = [
            'Order_Demand', 'demand_rolling_mean_7', 'demand_rolling_mean_14', 'demand_rolling_mean_30',
            'demand_rolling_std_7', 'demand_rolling_std_14', 'demand_rolling_std_30',
            'demand_lag_1', 'demand_lag_7', 'demand_zscore', 'demand_ratio',
            'day_of_week', 'month', 'is_weekend'
        ]
        
        # Remove rows with missing values
        df_clean = df_features.dropna(subset=self.feature_columns)
        
        if len(df_clean) == 0:
            raise ValueError("No valid data for training after removing missing values")
        
        # Prepare feature matrix
        X = df_clean[self.feature_columns].values
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Isolation Forest
        self.isolation_forest = IsolationForest(
            contamination=self.contamination,
            random_state=42,
            n_estimators=100
        )
        
        start_time = datetime.now()
        self.isolation_forest.fit(X_scaled)
        training_duration = (datetime.now() - start_time).total_seconds()
        
        # Evaluate on training data
        anomaly_scores = self.isolation_forest.decision_function(X_scaled)
        anomaly_labels = self.isolation_forest.predict(X_scaled)
        
        # Calculate statistics
        n_anomalies = np.sum(anomaly_labels == -1)
        anomaly_rate = n_anomalies / len(anomaly_labels)
        
        self.is_trained = True
        
        results = {
            'training_duration_seconds': training_duration,
            'total_samples': len(df_clean),
            'detected_anomalies': n_anomalies,
            'anomaly_rate': anomaly_rate,
            'contamination_target': self.contamination,
            'feature_count': len(self.feature_columns)
        }
        
        logger.info(f"Training completed in {training_duration:.2f} seconds")
        logger.info(f"Detected {n_anomalies} anomalies ({anomaly_rate:.2%}) in training data")
        
        return results
    
    def detect_anomalies(self, df: pd.DataFrame) -> pd.DataFrame:
        """Detect anomalies in demand data"""
        if not self.is_trained:
            raise ValueError("Model must be trained before detecting anomalies")
        
        # Prepare features
        df_features = self.prepare_features(df)
        df_clean = df_features.dropna(subset=self.feature_columns)
        
        if len(df_clean) == 0:
            logger.warning("No valid data for anomaly detection")
            return pd.DataFrame()
        
        # Scale features
        X = df_clean[self.feature_columns].values
        X_scaled = self.scaler.transform(X)
        
        # Detect anomalies
        anomaly_scores = self.isolation_forest.decision_function(X_scaled)
        anomaly_labels = self.isolation_forest.predict(X_scaled)
        
        # Add results to dataframe
        df_results = df_clean.copy()
        df_results['anomaly_score'] = anomaly_scores
        df_results['is_anomaly'] = (anomaly_labels == -1)
        df_results['anomaly_confidence'] = np.abs(anomaly_scores)
        
        logger.info(f"Detected {np.sum(anomaly_labels == -1)} anomalies in {len(df_clean)} samples")
        
        return df_results
    
    def generate_stock_alerts(self, df: pd.DataFrame, current_stock: Optional[Dict[str, float]] = None) -> List[StockAlert]:
        """Generate stock alerts based on anomaly detection and demand patterns"""
        if not self.is_trained:
            raise ValueError("Model must be trained before generating alerts")
        
        # Detect anomalies
        df_anomalies = self.detect_anomalies(df)
        
        if len(df_anomalies) == 0:
            return []
        
        alerts = []
        
        # Group by product and warehouse
        for (product_code, warehouse), group in df_anomalies.groupby(['Product_Code', 'Warehouse']):
            
            # Get recent data (last 30 days)
            recent_data = group.tail(30)
            
            if len(recent_data) == 0:
                continue
            
            # Calculate baseline metrics
            avg_demand = recent_data['demand_rolling_mean_30'].iloc[-1]
            current_demand = recent_data['Order_Demand'].iloc[-1]
            demand_ratio = recent_data['demand_ratio'].iloc[-1]
            
            # Get current stock level
            stock_key = f"{product_code}_{warehouse}"
            current_stock_level = current_stock.get(stock_key) if current_stock else None
            
            # Check for different alert types
            alerts.extend(self._check_stockout_risk(
                product_code, warehouse, recent_data, avg_demand, current_demand, 
                demand_ratio, current_stock_level
            ))
            
            alerts.extend(self._check_surge_demand(
                product_code, warehouse, recent_data, avg_demand, current_demand, 
                demand_ratio, current_stock_level
            ))
            
            alerts.extend(self._check_anomaly_alerts(
                product_code, warehouse, recent_data, current_stock_level
            ))
        
        logger.info(f"Generated {len(alerts)} stock alerts")
        
        return alerts
    
    def _check_stockout_risk(self, product_code: str, warehouse: str, data: pd.DataFrame,
                           avg_demand: float, current_demand: float, demand_ratio: float,
                           current_stock: Optional[float]) -> List[StockAlert]:
        """Check for stockout risk"""
        alerts = []
        
        # Low demand anomaly (potential stockout indicator)
        if demand_ratio < self.stockout_threshold:
            confidence = min(0.9, abs(demand_ratio - self.stockout_threshold) * 10)
            
            if confidence >= self.confidence_threshold:
                alert = DataModelFactory.create_stock_alert(
                    sku_id=product_code,
                    warehouse_id=warehouse,
                    alert_type="stockout_risk",
                    predicted_demand=current_demand,
                    confidence_score=confidence,
                    recommended_action="Monitor stock levels closely. Potential stockout risk detected.",
                    current_stock=current_stock,
                    cost_impact=avg_demand * 5.0 if avg_demand > 0 else None  # Estimated cost of stockout
                )
                alerts.append(alert)
        
        # Stock level vs demand check
        if current_stock is not None and avg_demand > 0:
            days_of_stock = current_stock / avg_demand
            
            if days_of_stock < 7:  # Less than a week of stock
                confidence = max(0.6, min(0.95, (7 - days_of_stock) / 7))
                
                alert = DataModelFactory.create_stock_alert(
                    sku_id=product_code,
                    warehouse_id=warehouse,
                    alert_type="low_stock",
                    predicted_demand=avg_demand,
                    confidence_score=confidence,
                    recommended_action=f"Reorder immediately. Only {days_of_stock:.1f} days of stock remaining.",
                    current_stock=current_stock,
                    cost_impact=avg_demand * days_of_stock * 2.0
                )
                alerts.append(alert)
        
        return alerts
    
    def _check_surge_demand(self, product_code: str, warehouse: str, data: pd.DataFrame,
                          avg_demand: float, current_demand: float, demand_ratio: float,
                          current_stock: Optional[float]) -> List[StockAlert]:
        """Check for surge demand"""
        alerts = []
        
        # High demand anomaly (surge detection)
        if demand_ratio > self.surge_threshold:
            confidence = min(0.95, (demand_ratio - self.surge_threshold) / self.surge_threshold)
            
            if confidence >= self.confidence_threshold:
                alert = DataModelFactory.create_stock_alert(
                    sku_id=product_code,
                    warehouse_id=warehouse,
                    alert_type="surge_demand",
                    predicted_demand=current_demand,
                    confidence_score=confidence,
                    recommended_action="Surge demand detected. Consider increasing stock levels.",
                    current_stock=current_stock,
                    cost_impact=current_demand * 1.5  # Estimated opportunity cost
                )
                alerts.append(alert)
        
        return alerts
    
    def _check_anomaly_alerts(self, product_code: str, warehouse: str, data: pd.DataFrame,
                            current_stock: Optional[float]) -> List[StockAlert]:
        """Check for general anomaly alerts"""
        alerts = []
        
        # Recent anomalies
        recent_anomalies = data[data['is_anomaly'] == True].tail(5)
        
        if len(recent_anomalies) >= 2:  # Multiple recent anomalies
            avg_confidence = recent_anomalies['anomaly_confidence'].mean()
            
            if avg_confidence >= self.confidence_threshold:
                latest_demand = data['Order_Demand'].iloc[-1]
                
                alert = DataModelFactory.create_stock_alert(
                    sku_id=product_code,
                    warehouse_id=warehouse,
                    alert_type="pattern_anomaly",
                    predicted_demand=latest_demand,
                    confidence_score=avg_confidence,
                    recommended_action="Unusual demand pattern detected. Review inventory strategy.",
                    current_stock=current_stock,
                    cost_impact=None
                )
                alerts.append(alert)
        
        return alerts
    
    def save_model(self, filepath: str) -> None:
        """Save trained model"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        import pickle
        
        model_data = {
            'isolation_forest': self.isolation_forest,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'contamination': self.contamination,
            'stockout_threshold': self.stockout_threshold,
            'surge_threshold': self.surge_threshold,
            'confidence_threshold': self.confidence_threshold,
            'is_trained': self.is_trained
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Anomaly detection model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """Load trained model"""
        import pickle
        
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.isolation_forest = model_data['isolation_forest']
        self.scaler = model_data['scaler']
        self.feature_columns = model_data['feature_columns']
        self.contamination = model_data['contamination']
        self.stockout_threshold = model_data['stockout_threshold']
        self.surge_threshold = model_data['surge_threshold']
        self.confidence_threshold = model_data['confidence_threshold']
        self.is_trained = model_data['is_trained']
        
        logger.info(f"Anomaly detection model loaded from {filepath}")


class RealTimeAnomalyMonitor:
    """Real-time anomaly monitoring for live data streams"""
    
    def __init__(self, detector: AnomalyDetector, alert_callback=None):
        """
        Initialize real-time monitor
        
        Args:
            detector: Trained anomaly detector
            alert_callback: Function to call when alerts are generated
        """
        self.detector = detector
        self.alert_callback = alert_callback
        self.alert_history = []
    
    def process_new_data(self, new_data: pd.DataFrame, current_stock: Optional[Dict[str, float]] = None) -> List[StockAlert]:
        """Process new incoming data and generate alerts"""
        if not self.detector.is_trained:
            logger.warning("Detector not trained. Cannot process new data.")
            return []
        
        # Generate alerts
        alerts = self.detector.generate_stock_alerts(new_data, current_stock)
        
        # Filter for urgent alerts only
        urgent_alerts = [alert for alert in alerts if alert.is_urgent()]
        
        # Store in history
        self.alert_history.extend(urgent_alerts)
        
        # Call callback if provided
        if self.alert_callback and urgent_alerts:
            self.alert_callback(urgent_alerts)
        
        logger.info(f"Processed new data. Generated {len(urgent_alerts)} urgent alerts.")
        
        return urgent_alerts
    
    def get_alert_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get summary of alerts from last N hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        recent_alerts = [
            alert for alert in self.alert_history 
            if alert.created_at >= cutoff_time
        ]
        
        alert_types = {}
        for alert in recent_alerts:
            alert_types[alert.alert_type] = alert_types.get(alert.alert_type, 0) + 1
        
        return {
            'total_alerts': len(recent_alerts),
            'alert_types': alert_types,
            'time_period_hours': hours,
            'alerts': recent_alerts
        }