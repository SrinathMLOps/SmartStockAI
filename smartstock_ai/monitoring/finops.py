"""
FinOps monitoring and cost tracking utilities
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
import json

from config.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CostTracker:
    """Track and monitor ML model costs"""
    
    def __init__(self):
        self.cost_history = []
        self.budget_alerts = []
        
    def track_training_cost(self, model_id: str, duration_minutes: float, 
                          compute_type: str = "cpu", region: str = "uk-south") -> float:
        """Track training costs"""
        
        # Simulated cost calculation (replace with actual Azure pricing)
        cost_per_minute = {
            "cpu": 0.10,      # £0.10 per minute
            "gpu": 0.50,      # £0.50 per minute
            "premium": 1.00   # £1.00 per minute
        }
        
        base_cost = duration_minutes * cost_per_minute.get(compute_type, 0.10)
        
        # Regional multiplier
        regional_multiplier = {"uk-south": 1.0, "uk-west": 1.05}.get(region, 1.0)
        total_cost = base_cost * regional_multiplier
        
        cost_record = {
            "timestamp": datetime.now(),
            "model_id": model_id,
            "cost_type": "training",
            "duration_minutes": duration_minutes,
            "compute_type": compute_type,
            "region": region,
            "cost_gbp": total_cost
        }
        
        self.cost_history.append(cost_record)
        logger.info(f"Training cost tracked: £{total_cost:.2f} for {model_id}")
        
        return total_cost
    
    def track_inference_cost(self, model_id: str, prediction_count: int, 
                           compute_type: str = "cpu") -> float:
        """Track inference costs"""
        
        # Cost per 1000 predictions
        cost_per_1k_predictions = {
            "cpu": 0.01,      # £0.01 per 1000 predictions
            "gpu": 0.05,      # £0.05 per 1000 predictions
            "edge": 0.005     # £0.005 per 1000 predictions
        }
        
        base_cost = (prediction_count / 1000) * cost_per_1k_predictions.get(compute_type, 0.01)
        
        cost_record = {
            "timestamp": datetime.now(),
            "model_id": model_id,
            "cost_type": "inference",
            "prediction_count": prediction_count,
            "compute_type": compute_type,
            "cost_gbp": base_cost
        }
        
        self.cost_history.append(cost_record)
        
        return base_cost
    
    def get_daily_costs(self, days: int = 30) -> pd.DataFrame:
        """Get daily cost breakdown"""
        if not self.cost_history:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.cost_history)
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
        
        # Filter last N days
        cutoff_date = datetime.now().date() - timedelta(days=days)
        df = df[df['date'] >= cutoff_date]
        
        # Group by date and cost type
        daily_costs = df.groupby(['date', 'cost_type'])['cost_gbp'].sum().unstack(fill_value=0)
        daily_costs['total'] = daily_costs.sum(axis=1)
        
        return daily_costs
    
    def get_model_costs(self, model_id: Optional[str] = None) -> Dict[str, Any]:
        """Get cost breakdown by model"""
        if not self.cost_history:
            return {}
        
        df = pd.DataFrame(self.cost_history)
        
        if model_id:
            df = df[df['model_id'] == model_id]
        
        model_costs = df.groupby(['model_id', 'cost_type'])['cost_gbp'].sum().unstack(fill_value=0)
        model_costs['total'] = model_costs.sum(axis=1)
        
        return model_costs.to_dict('index')
    
    def check_budget_alerts(self, monthly_budget: float = 1000.0) -> List[Dict[str, Any]]:
        """Check for budget alerts"""
        current_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Calculate current month spending
        df = pd.DataFrame(self.cost_history)
        if len(df) == 0:
            return []
        
        current_month_costs = df[pd.to_datetime(df['timestamp']) >= current_month_start]['cost_gbp'].sum()
        
        alerts = []
        
        # Budget threshold alerts
        thresholds = [0.8, 0.9, 1.0, 1.2]  # 80%, 90%, 100%, 120%
        
        for threshold in thresholds:
            threshold_amount = monthly_budget * threshold
            
            if current_month_costs >= threshold_amount:
                alert = {
                    "alert_type": "budget_threshold",
                    "threshold_percentage": threshold * 100,
                    "threshold_amount": threshold_amount,
                    "current_spending": current_month_costs,
                    "budget": monthly_budget,
                    "severity": "critical" if threshold >= 1.0 else "warning",
                    "timestamp": datetime.now()
                }
                alerts.append(alert)
        
        return alerts


class ROICalculator:
    """Calculate ROI for ML models"""
    
    def __init__(self):
        self.roi_history = []
    
    def calculate_forecast_roi(self, model_id: str, training_cost: float, 
                             inference_cost: float, accuracy_improvement: float,
                             inventory_value: float) -> Dict[str, Any]:
        """Calculate ROI for forecasting models"""
        
        # Estimate cost savings from improved accuracy
        # Better forecasting reduces overstock and stockout costs
        baseline_accuracy = 0.70  # Assume 70% baseline accuracy
        accuracy_gain = max(0, accuracy_improvement - baseline_accuracy)
        
        # Cost savings calculation
        overstock_reduction = inventory_value * 0.05 * accuracy_gain  # 5% of inventory per accuracy point
        stockout_reduction = inventory_value * 0.10 * accuracy_gain   # 10% of inventory per accuracy point
        total_savings = overstock_reduction + stockout_reduction
        
        # ROI calculation
        total_cost = training_cost + inference_cost
        roi = (total_savings - total_cost) / total_cost if total_cost > 0 else 0
        
        roi_record = {
            "timestamp": datetime.now(),
            "model_id": model_id,
            "training_cost": training_cost,
            "inference_cost": inference_cost,
            "total_cost": total_cost,
            "accuracy_improvement": accuracy_improvement,
            "estimated_savings": total_savings,
            "roi_percentage": roi * 100,
            "payback_months": total_cost / (total_savings / 12) if total_savings > 0 else float('inf')
        }
        
        self.roi_history.append(roi_record)
        
        logger.info(f"ROI calculated for {model_id}: {roi:.2%}")
        
        return roi_record
    
    def get_roi_summary(self) -> Dict[str, Any]:
        """Get ROI summary across all models"""
        if not self.roi_history:
            return {}
        
        df = pd.DataFrame(self.roi_history)
        
        summary = {
            "total_models": len(df),
            "average_roi": df['roi_percentage'].mean(),
            "total_investment": df['total_cost'].sum(),
            "total_savings": df['estimated_savings'].sum(),
            "positive_roi_models": len(df[df['roi_percentage'] > 0]),
            "best_performing_model": df.loc[df['roi_percentage'].idxmax(), 'model_id'] if len(df) > 0 else None,
            "worst_performing_model": df.loc[df['roi_percentage'].idxmin(), 'model_id'] if len(df) > 0 else None
        }
        
        return summary


class FinOpsDashboard:
    """FinOps dashboard for comprehensive cost monitoring"""
    
    def __init__(self):
        self.cost_tracker = CostTracker()
        self.roi_calculator = ROICalculator()
    
    def get_dashboard_data(self, days: int = 30) -> Dict[str, Any]:
        """Get comprehensive dashboard data"""
        
        # Cost data
        daily_costs = self.cost_tracker.get_daily_costs(days)
        model_costs = self.cost_tracker.get_model_costs()
        budget_alerts = self.cost_tracker.check_budget_alerts()
        
        # ROI data
        roi_summary = self.roi_calculator.get_roi_summary()
        
        # Performance metrics
        total_spending = sum(record['cost_gbp'] for record in self.cost_tracker.cost_history)
        
        dashboard_data = {
            "summary": {
                "total_spending_gbp": total_spending,
                "daily_average_gbp": total_spending / max(days, 1),
                "active_models": len(model_costs),
                "budget_alerts": len(budget_alerts)
            },
            "costs": {
                "daily_breakdown": daily_costs.to_dict('index') if not daily_costs.empty else {},
                "model_breakdown": model_costs,
                "recent_spending": daily_costs.tail(7).to_dict('index') if not daily_costs.empty else {}
            },
            "roi": roi_summary,
            "alerts": budget_alerts,
            "recommendations": self._generate_recommendations(daily_costs, model_costs, roi_summary),
            "timestamp": datetime.now()
        }
        
        return dashboard_data
    
    def _generate_recommendations(self, daily_costs: pd.DataFrame, 
                                model_costs: Dict, roi_summary: Dict) -> List[str]:
        """Generate cost optimization recommendations"""
        recommendations = []
        
        # High spending models
        if model_costs:
            high_cost_models = {k: v for k, v in model_costs.items() 
                              if isinstance(v, dict) and v.get('total', 0) > 100}
            
            if high_cost_models:
                recommendations.append(
                    f"Review high-cost models: {', '.join(high_cost_models.keys())}. "
                    f"Consider optimization or reduced training frequency."
                )
        
        # ROI recommendations
        if roi_summary and roi_summary.get('average_roi', 0) < 10:
            recommendations.append(
                "Average ROI is below 10%. Consider improving model accuracy or "
                "reducing training costs through hyperparameter optimization."
            )
        
        # Spending trends
        if not daily_costs.empty and len(daily_costs) >= 7:
            recent_avg = daily_costs.tail(7)['total'].mean()
            overall_avg = daily_costs['total'].mean()
            
            if recent_avg > overall_avg * 1.2:
                recommendations.append(
                    "Recent spending is 20% above average. Review recent training activities "
                    "and consider implementing cost controls."
                )
        
        # Default recommendations
        if not recommendations:
            recommendations.extend([
                "Monitor model performance regularly to ensure cost-effectiveness.",
                "Consider implementing automated retraining schedules to optimize costs.",
                "Review compute resource allocation during off-peak hours."
            ])
        
        return recommendations
    
    def export_cost_report(self, filepath: str, days: int = 30) -> None:
        """Export cost report to file"""
        dashboard_data = self.get_dashboard_data(days)
        
        with open(filepath, 'w') as f:
            json.dump(dashboard_data, f, indent=2, default=str)
        
        logger.info(f"Cost report exported to {filepath}")


class AutoScaler:
    """Automatic scaling based on cost and performance metrics"""
    
    def __init__(self, finops_dashboard: FinOpsDashboard):
        self.dashboard = finops_dashboard
        self.scaling_history = []
    
    def should_scale_down(self, current_hour: int) -> bool:
        """Determine if system should scale down based on schedule and costs"""
        
        # Scale down outside forecast windows (5 AM - 10 AM)
        if not (5 <= current_hour <= 10):
            return True
        
        # Scale down if budget exceeded
        budget_alerts = self.dashboard.cost_tracker.check_budget_alerts()
        critical_alerts = [a for a in budget_alerts if a.get('severity') == 'critical']
        
        if critical_alerts:
            return True
        
        return False
    
    def get_scaling_recommendation(self) -> Dict[str, Any]:
        """Get scaling recommendation based on current conditions"""
        current_hour = datetime.now().hour
        
        recommendation = {
            "timestamp": datetime.now(),
            "current_hour": current_hour,
            "should_scale_down": self.should_scale_down(current_hour),
            "reason": "",
            "recommended_nodes": 0
        }
        
        if self.should_scale_down(current_hour):
            if not (5 <= current_hour <= 10):
                recommendation["reason"] = "Outside forecast window (5 AM - 10 AM)"
                recommendation["recommended_nodes"] = 0
            else:
                recommendation["reason"] = "Budget constraints detected"
                recommendation["recommended_nodes"] = 1  # Minimal scaling
        else:
            recommendation["reason"] = "Within forecast window and budget"
            recommendation["recommended_nodes"] = min(3, max(1, current_hour - 4))  # Scale based on time
        
        self.scaling_history.append(recommendation)
        
        return recommendation