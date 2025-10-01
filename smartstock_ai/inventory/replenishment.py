"""
Replenishment and scaling recommendation system
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import logging

from smartstock_ai.data.models import StockAlert, AlertLevel, DataModelFactory
from config.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReplenishmentEngine:
    """Automated replenishment recommendations based on forecasts"""
    
    def __init__(self):
        self.replenishment_history = []
        self.safety_stock_multiplier = 1.5
        self.lead_time_days = 7
        
    def analyze_stock_levels(self, forecasts: List[Dict], current_inventory: Dict[str, float]) -> List[Dict[str, Any]]:
        """Analyze stock levels against forecasts and generate recommendations"""
        
        recommendations = []
        
        for forecast in forecasts:
            sku_id = forecast['sku_id']
            warehouse_id = forecast['warehouse_id']
            predicted_demand = forecast['predicted_demand']
            confidence = forecast['confidence_score']
            
            # Get current stock
            stock_key = f"{sku_id}_{warehouse_id}"
            current_stock = current_inventory.get(stock_key, 0)
            
            # Calculate metrics
            analysis = self._calculate_stock_metrics(
                current_stock, predicted_demand, confidence
            )
            
            # Generate recommendation
            recommendation = self._generate_recommendation(
                sku_id, warehouse_id, analysis
            )
            
            recommendations.append(recommendation)
        
        logger.info(f"Generated {len(recommendations)} replenishment recommendations")
        return recommendations
    
    def _calculate_stock_metrics(self, current_stock: float, predicted_demand: float, 
                               confidence: float) -> Dict[str, Any]:
        """Calculate stock analysis metrics"""
        
        # Days of stock remaining
        days_of_stock = current_stock / max(predicted_demand, 1)
        
        # Safety stock calculation
        safety_stock = predicted_demand * self.safety_stock_multiplier
        
        # Reorder point (lead time demand + safety stock)
        reorder_point = (predicted_demand * self.lead_time_days) + safety_stock
        
        # Stock status
        if current_stock <= reorder_point:
            if days_of_stock <= 3:
                status = "critical_low"
            elif days_of_stock <= 7:
                status = "low"
            else:
                status = "reorder_needed"
        elif current_stock > predicted_demand * 30:  # More than 30 days
            status = "overstock"
        else:
            status = "adequate"
        
        return {
            'current_stock': current_stock,
            'predicted_demand': predicted_demand,
            'days_of_stock': days_of_stock,
            'safety_stock': safety_stock,
            'reorder_point': reorder_point,
            'status': status,
            'confidence': confidence
        }
    
    def _generate_recommendation(self, sku_id: str, warehouse_id: str, 
                               analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate specific recommendation based on analysis"""
        
        status = analysis['status']
        days_of_stock = analysis['days_of_stock']
        predicted_demand = analysis['predicted_demand']
        confidence = analysis['confidence']
        
        if status == "critical_low":
            action = "urgent_reorder"
            priority = "high"
            quantity = predicted_demand * 14  # 2 weeks supply
            reason = f"Critical: Only {days_of_stock:.1f} days of stock remaining"
            
        elif status == "low":
            action = "reorder"
            priority = "medium"
            quantity = predicted_demand * 21  # 3 weeks supply
            reason = f"Low stock: {days_of_stock:.1f} days remaining"
            
        elif status == "reorder_needed":
            action = "schedule_reorder"
            priority = "low"
            quantity = predicted_demand * 28  # 4 weeks supply
            reason = "Approaching reorder point"
            
        elif status == "overstock":
            action = "reduce_orders"
            priority = "low"
            quantity = 0
            reason = f"Overstock: {days_of_stock:.1f} days of inventory"
            
        else:  # adequate
            action = "monitor"
            priority = "low"
            quantity = 0
            reason = "Stock levels adequate"
        
        # Adjust for confidence
        if confidence < 0.7:
            priority = "low"
            quantity *= 0.8  # Reduce quantity for low confidence
        
        recommendation = {
            'sku_id': sku_id,
            'warehouse_id': warehouse_id,
            'action': action,
            'priority': priority,
            'recommended_quantity': quantity,
            'reason': reason,
            'analysis': analysis,
            'timestamp': datetime.now()
        }
        
        return recommendation


class ScalingRecommendationEngine:
    """Generate scaling recommendations for inventory management"""
    
    def __init__(self):
        self.scaling_history = []
        
    def generate_scaling_recommendations(self, warehouse_forecasts: Dict[str, List[Dict]], 
                                       current_capacity: Dict[str, float]) -> List[Dict[str, Any]]:
        """Generate warehouse scaling recommendations"""
        
        recommendations = []
        
        for warehouse_id, forecasts in warehouse_forecasts.items():
            
            # Calculate total predicted demand
            total_demand = sum(f['predicted_demand'] for f in forecasts)
            avg_confidence = np.mean([f['confidence_score'] for f in forecasts])
            
            # Get current capacity
            current_cap = current_capacity.get(warehouse_id, 10000)  # Default capacity
            
            # Calculate utilization
            utilization = total_demand / current_cap
            
            # Generate recommendation
            recommendation = self._generate_scaling_recommendation(
                warehouse_id, utilization, avg_confidence, total_demand, current_cap
            )
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def _generate_scaling_recommendation(self, warehouse_id: str, utilization: float,
                                       confidence: float, demand: float, capacity: float) -> Dict[str, Any]:
        """Generate specific scaling recommendation"""
        
        if utilization > 0.9:  # Over 90% utilization
            action = "scale_up"
            priority = "high"
            recommended_capacity = capacity * 1.3  # 30% increase
            reason = f"High utilization: {utilization:.1%}"
            
        elif utilization > 0.8:  # Over 80% utilization
            action = "monitor_closely"
            priority = "medium"
            recommended_capacity = capacity * 1.1  # 10% increase
            reason = f"Approaching capacity: {utilization:.1%}"
            
        elif utilization < 0.5:  # Under 50% utilization
            action = "consider_scale_down"
            priority = "low"
            recommended_capacity = capacity * 0.8  # 20% decrease
            reason = f"Low utilization: {utilization:.1%}"
            
        else:
            action = "maintain"
            priority = "low"
            recommended_capacity = capacity
            reason = f"Optimal utilization: {utilization:.1%}"
        
        # Adjust for confidence
        if confidence < 0.7:
            priority = "low"
            if action == "scale_up":
                recommended_capacity = capacity * 1.1  # Smaller increase for low confidence
        
        return {
            'warehouse_id': warehouse_id,
            'action': action,
            'priority': priority,
            'current_capacity': capacity,
            'recommended_capacity': recommended_capacity,
            'utilization': utilization,
            'confidence': confidence,
            'reason': reason,
            'timestamp': datetime.now()
        }


class AlertGenerator:
    """Generate high-priority alerts for immediate action"""
    
    def __init__(self):
        self.alert_history = []
        
    def generate_stockout_alerts(self, recommendations: List[Dict[str, Any]]) -> List[StockAlert]:
        """Generate stockout alerts from recommendations"""
        
        alerts = []
        
        for rec in recommendations:
            if rec['action'] in ['urgent_reorder', 'reorder'] and rec['priority'] in ['high', 'medium']:
                
                # Determine alert level
                if rec['action'] == 'urgent_reorder':
                    alert_level = AlertLevel.CRITICAL
                else:
                    alert_level = AlertLevel.HIGH
                
                alert = StockAlert(
                    sku_id=rec['sku_id'],
                    warehouse_id=rec['warehouse_id'],
                    alert_type="stockout_risk",
                    alert_level=alert_level,
                    current_stock=rec['analysis']['current_stock'],
                    predicted_demand=rec['analysis']['predicted_demand'],
                    recommended_action=f"Order {rec['recommended_quantity']:.0f} units - {rec['reason']}",
                    confidence_score=rec['analysis']['confidence'],
                    cost_impact=rec['recommended_quantity'] * 10.0  # Estimated cost per unit
                )
                
                alerts.append(alert)
        
        # Store in history
        self.alert_history.extend(alerts)
        
        logger.info(f"Generated {len(alerts)} stockout alerts")
        return alerts
    
    def generate_surge_alerts(self, forecasts: List[Dict], historical_avg: Dict[str, float]) -> List[StockAlert]:
        """Generate surge demand alerts"""
        
        alerts = []
        
        for forecast in forecasts:
            sku_id = forecast['sku_id']
            warehouse_id = forecast['warehouse_id']
            predicted_demand = forecast['predicted_demand']
            confidence = forecast['confidence_score']
            
            # Get historical average
            hist_key = f"{sku_id}_{warehouse_id}"
            historical_demand = historical_avg.get(hist_key, predicted_demand)
            
            # Check for surge (300% of historical average)
            if predicted_demand > historical_demand * 3.0 and confidence > 0.7:
                
                alert = StockAlert(
                    sku_id=sku_id,
                    warehouse_id=warehouse_id,
                    alert_type="surge_demand",
                    alert_level=AlertLevel.HIGH,
                    current_stock=None,
                    predicted_demand=predicted_demand,
                    recommended_action=f"Surge detected: {predicted_demand:.0f} vs avg {historical_demand:.0f}. Increase stock levels.",
                    confidence_score=confidence,
                    cost_impact=predicted_demand * 5.0  # Opportunity cost
                )
                
                alerts.append(alert)
        
        logger.info(f"Generated {len(alerts)} surge alerts")
        return alerts


class InventoryOptimizer:
    """Complete inventory optimization system"""
    
    def __init__(self):
        self.replenishment_engine = ReplenishmentEngine()
        self.scaling_engine = ScalingRecommendationEngine()
        self.alert_generator = AlertGenerator()
        
    def optimize_inventory(self, forecasts: List[Dict], current_inventory: Dict[str, float],
                          warehouse_capacity: Dict[str, float], historical_averages: Dict[str, float]) -> Dict[str, Any]:
        """Complete inventory optimization"""
        
        # Generate replenishment recommendations
        replenishment_recs = self.replenishment_engine.analyze_stock_levels(forecasts, current_inventory)
        
        # Group forecasts by warehouse for scaling analysis
        warehouse_forecasts = {}
        for forecast in forecasts:
            warehouse = forecast['warehouse_id']
            if warehouse not in warehouse_forecasts:
                warehouse_forecasts[warehouse] = []
            warehouse_forecasts[warehouse].append(forecast)
        
        # Generate scaling recommendations
        scaling_recs = self.scaling_engine.generate_scaling_recommendations(warehouse_forecasts, warehouse_capacity)
        
        # Generate alerts
        stockout_alerts = self.alert_generator.generate_stockout_alerts(replenishment_recs)
        surge_alerts = self.alert_generator.generate_surge_alerts(forecasts, historical_averages)
        
        # Compile results
        optimization_results = {
            'timestamp': datetime.now(),
            'total_forecasts': len(forecasts),
            'replenishment_recommendations': replenishment_recs,
            'scaling_recommendations': scaling_recs,
            'stockout_alerts': [alert.to_dict() for alert in stockout_alerts],
            'surge_alerts': [alert.to_dict() for alert in surge_alerts],
            'summary': {
                'urgent_reorders': len([r for r in replenishment_recs if r['action'] == 'urgent_reorder']),
                'total_alerts': len(stockout_alerts) + len(surge_alerts),
                'warehouses_needing_scaling': len([r for r in scaling_recs if r['action'] == 'scale_up']),
                'critical_alerts': len([a for a in stockout_alerts + surge_alerts if a.alert_level == AlertLevel.CRITICAL])
            }
        }
        
        logger.info(f"Inventory optimization completed: {optimization_results['summary']}")
        
        return optimization_results