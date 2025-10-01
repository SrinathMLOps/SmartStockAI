# SmartStockAI Design Document

## Overview

SmartStockAI is a cloud-native MLOps platform built on Azure that provides intelligent SKU-level demand forecasting for UK logistics operations. The system combines machine learning models with FinOps principles to deliver cost-effective, automated inventory optimization. The platform integrates with existing ERP/WMS systems, provides real-time forecasting through FastAPI endpoints, and implements dynamic scaling to minimize cloud costs while maintaining high forecast accuracy.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        ERP[ERP Systems<br/>SAP/Oracle]
        WMS[WMS Systems]
        EXT[External Data<br/>UK Events/Weather]
    end
    
    subgraph "Azure Data Platform"
        SYNAPSE[Azure Synapse<br/>Data Warehouse]
        STORAGE[Azure Data Lake<br/>Storage Gen2]
    end
    
    subgraph "MLOps Pipeline"
        MLSTUDIO[Azure ML Studio<br/>Training & Experiments]
        MLFLOW[MLflow<br/>Model Registry]
        PIPELINE[Azure Pipelines<br/>CI/CD]
    end
    
    subgraph "Compute & Deployment"
        ACA[Azure Container Apps<br/>FastAPI Services]
        AKS[Azure Kubernetes<br/>Scalable Compute]
        FUNC[Azure Functions<br/>Event Triggers]
    end
    
    subgraph "Monitoring & FinOps"
        MONITOR[Azure Monitor<br/>Performance Metrics]
        COST[Cost Management API<br/>FinOps Dashboard]
        ALERTS[Alert System<br/>Notifications]
    end
    
    ERP --> SYNAPSE
    WMS --> SYNAPSE
    EXT --> STORAGE
    SYNAPSE --> MLSTUDIO
    STORAGE --> MLSTUDIO
    MLSTUDIO --> MLFLOW
    MLFLOW --> PIPELINE
    PIPELINE --> ACA
    PIPELINE --> AKS
    FUNC --> MLSTUDIO
    ACA --> MONITOR
    AKS --> MONITOR
    MONITOR --> COST
    COST --> ALERTS
```

### Regional Distribution

The system supports multi-region deployment across UK locations:
- **Primary Region**: UK South (London)
- **Secondary Region**: UK West (Cardiff)
- **Compute Scaling**: 0-3 nodes per region based on demand

## Components and Interfaces

### 1. Data Ingestion Layer

**Azure Synapse Analytics**
- Connects to SAP/Oracle ERP systems via native connectors
- Ingests WMS data through REST APIs and batch processing
- Processes external UK-specific data (weather, events, holidays)
- Implements data quality checks and validation rules

**Azure Data Lake Storage Gen2**
- Stores raw and processed data in Delta Lake format
- Maintains historical shipment logs (3+ years)
- Partitioned by warehouse location and date for optimal query performance

### 2. ML Training Pipeline

**Azure ML Studio**
- Hosts three core model types:
  - **Gradient Boosting**: Short-term SKU forecasting (1-7 days)
  - **LSTM Networks**: Seasonal trend detection (30-365 days)
  - **Anomaly Detection**: Stockout and surge alert models
- Automated hyperparameter tuning using Azure ML's HyperDrive
- Model versioning and experiment tracking through MLflow integration

**Training Orchestration**
- Scheduled training runs during cost-optimal windows (Mon-Fri, 5-10 AM)
- Event-driven retraining triggered by:
  - Model accuracy drops below 80%
  - Data drift detection exceeds threshold
  - Manual triggers from business users

### 3. Model Deployment & Serving

**FastAPI Services on Azure Container Apps**
- RESTful endpoints for real-time forecast requests
- Batch prediction capabilities for bulk SKU processing
- Model A/B testing framework for gradual rollouts
- Authentication via Azure AD integration

**API Endpoints**:
```
POST /api/v1/forecast/sku/{sku_id}
GET /api/v1/forecast/warehouse/{warehouse_id}
POST /api/v1/forecast/batch
GET /api/v1/health
GET /api/v1/model/status
```

### 4. Automation & Orchestration

**Azure Functions**
- **Model Drift Monitor**: Evaluates prediction accuracy every 4 hours
- **Cost Optimizer**: Scales compute resources based on forecast schedules
- **Alert Generator**: Sends notifications for stockouts, surges, and system issues
- **Data Quality Checker**: Validates incoming data streams

**Azure Pipelines (CI/CD)**
- Automated model testing and validation
- Blue-green deployment strategy for zero-downtime updates
- Infrastructure as Code using ARM templates and Terraform
- Integration testing with staging environments

### 5. Monitoring & FinOps

**Azure Monitor Integration**
- Custom metrics for forecast accuracy, latency, and throughput
- Application Insights for detailed performance telemetry
- Log Analytics for centralized logging and debugging

**Cost Management Dashboard**
- Real-time tracking of compute costs per model
- ROI calculations: (Cost Savings from Predictions) / (Training + Inference Costs)
- Budget alerts and spending forecasts
- Resource utilization optimization recommendations

## Data Models

### Core Entities

**SKU Forecast Model**
```python
class SKUForecast:
    sku_id: str
    warehouse_id: str
    forecast_date: datetime
    predicted_demand: float
    confidence_score: float
    model_version: str
    created_at: datetime
    
class HistoricalDemand:
    sku_id: str
    warehouse_id: str
    date: datetime
    actual_demand: int
    shipment_count: int
    seasonal_factors: dict
    
class ModelMetrics:
    model_id: str
    accuracy_score: float
    mae: float  # Mean Absolute Error
    mape: float  # Mean Absolute Percentage Error
    training_cost: float
    inference_cost: float
    last_updated: datetime
```

### Data Pipeline Schema

**Raw Data Sources**
- ERP extracts: Daily batch files (CSV/JSON)
- WMS streams: Real-time API calls (REST/GraphQL)
- External data: Weather APIs, UK holiday calendars

**Processed Data Storage**
- Delta Lake tables partitioned by warehouse and date
- Feature engineering pipeline creates ML-ready datasets
- Data retention: 3 years for training, 7 years for compliance

## Error Handling

### Data Quality Issues
- **Missing Data**: Use interpolation for gaps < 3 days, flag for manual review if longer
- **Outlier Detection**: Statistical methods (IQR, Z-score) to identify anomalous demand
- **Schema Changes**: Automated schema evolution with backward compatibility checks

### Model Performance Degradation
- **Accuracy Monitoring**: Continuous evaluation against actual demand
- **Drift Detection**: Statistical tests (KS test, PSI) on feature distributions
- **Fallback Strategy**: Revert to previous model version if new model underperforms

### Infrastructure Failures
- **Multi-Region Failover**: Automatic switching to secondary UK region
- **Circuit Breaker Pattern**: Prevent cascade failures in API calls
- **Graceful Degradation**: Serve cached predictions if real-time inference fails

### Cost Overruns
- **Budget Alerts**: Notifications at 80%, 90%, and 100% of monthly budget
- **Emergency Scaling**: Automatic scale-down if costs exceed 120% of budget
- **Resource Quotas**: Hard limits on compute resources per environment

## Testing Strategy

### Unit Testing
- **Model Components**: Test individual ML algorithms with synthetic data
- **API Endpoints**: Validate request/response formats and error handling
- **Data Processing**: Test ETL pipelines with various data quality scenarios
- **Coverage Target**: 85% code coverage for all components

### Integration Testing
- **End-to-End Workflows**: Test complete data ingestion → training → deployment pipeline
- **External System Integration**: Mock ERP/WMS systems for reliable testing
- **Performance Testing**: Load testing with realistic data volumes and request patterns

### Model Validation
- **Backtesting**: Validate models against historical data (train on N-1 years, test on year N)
- **Cross-Validation**: Time-series split validation to prevent data leakage
- **A/B Testing**: Compare new models against current production models
- **Business Metrics**: Validate that ML improvements translate to business value

### Monitoring & Alerting Tests
- **Synthetic Monitoring**: Automated tests that simulate user workflows
- **Chaos Engineering**: Intentional failure injection to test resilience
- **Cost Simulation**: Test cost optimization algorithms with various scenarios

### Security Testing
- **Authentication**: Verify Azure AD integration and token validation
- **Authorization**: Test role-based access controls for different user types
- **Data Privacy**: Ensure compliance with UK GDPR requirements
- **Vulnerability Scanning**: Regular security assessments of deployed services