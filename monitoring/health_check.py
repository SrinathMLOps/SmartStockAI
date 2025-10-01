"""
Comprehensive health check and system validation
"""
import requests
import json
import time
from datetime import datetime
import sys
import os

# Add project root to path
sys.path.append('.')

from smartstock_ai.data.loader import DataLoader
from smartstock_ai.models.gradient_boosting import GradientBoostingForecaster

class SystemHealthChecker:
    """Comprehensive system health validation"""
    
    def __init__(self):
        self.api_base_url = "http://localhost:8000"
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'tests': {},
            'overall_status': 'unknown'
        }
    
    def test_data_pipeline(self):
        """Test data loading and processing"""
        print("🔍 Testing Data Pipeline...")
        
        try:
            loader = DataLoader()
            data = loader.load_data()
            
            # Basic validation
            assert len(data) > 0, "No data loaded"
            assert 'Product_Code' in data.columns, "Missing Product_Code column"
            assert 'Order_Demand' in data.columns, "Missing Order_Demand column"
            
            self.results['tests']['data_pipeline'] = {
                'status': 'PASS',
                'records_loaded': len(data),
                'columns': list(data.columns),
                'date_range': f"{data['Date'].min()} to {data['Date'].max()}"
            }
            
            print(f"  ✅ Data Pipeline: {len(data):,} records loaded")
            return True
            
        except Exception as e:
            self.results['tests']['data_pipeline'] = {
                'status': 'FAIL',
                'error': str(e)
            }
            print(f"  ❌ Data Pipeline: {e}")
            return False
    
    def test_model_training(self):
        """Test model training capability"""
        print("🤖 Testing Model Training...")
        
        try:
            # Load sample data
            loader = DataLoader()
            data = loader.load_data().sample(n=1000, random_state=42)
            
            # Add basic features
            data['month'] = data['Date'].dt.month
            data['day_of_week'] = data['Date'].dt.dayofweek
            
            # Train model
            forecaster = GradientBoostingForecaster()
            results = forecaster.train(data.dropna())
            
            # Validate results
            assert 'model_id' in results, "No model ID returned"
            assert results['validation_metrics']['mae'] > 0, "Invalid MAE"
            
            self.results['tests']['model_training'] = {
                'status': 'PASS',
                'model_id': results['model_id'],
                'mae': results['validation_metrics']['mae'],
                'r2_score': results['validation_metrics']['r2_score'],
                'training_time': results['training_duration_minutes']
            }
            
            print(f"  ✅ Model Training: MAE={results['validation_metrics']['mae']:.2f}")
            return True
            
        except Exception as e:
            self.results['tests']['model_training'] = {
                'status': 'FAIL',
                'error': str(e)
            }
            print(f"  ❌ Model Training: {e}")
            return False
    
    def test_api_endpoints(self):
        """Test API endpoints"""
        print("🌐 Testing API Endpoints...")
        
        endpoints_to_test = [
            ('GET', '/health', None),
            ('GET', '/api/v1/model/status', None),
            ('GET', '/api/v1/alerts', None)
        ]
        
        api_results = {}
        
        for method, endpoint, payload in endpoints_to_test:
            try:
                url = f"{self.api_base_url}{endpoint}"
                
                if method == 'GET':
                    response = requests.get(url, timeout=10)
                elif method == 'POST':
                    response = requests.post(url, json=payload, timeout=30)
                
                api_results[endpoint] = {
                    'status_code': response.status_code,
                    'response_time_ms': response.elapsed.total_seconds() * 1000,
                    'success': response.status_code == 200
                }
                
                status = "✅" if response.status_code == 200 else "❌"
                print(f"  {status} {method} {endpoint}: {response.status_code} ({response.elapsed.total_seconds()*1000:.0f}ms)")
                
            except Exception as e:
                api_results[endpoint] = {
                    'error': str(e),
                    'success': False
                }
                print(f"  ❌ {method} {endpoint}: {e}")
        
        # Test forecast endpoint if API is running
        if api_results.get('/health', {}).get('success'):
            try:
                forecast_payload = {
                    "sku_id": "Product_0001",
                    "warehouse_id": "Whse_A", 
                    "forecast_days": 3,
                    "model_type": "gradient_boosting"
                }
                
                response = requests.post(
                    f"{self.api_base_url}/api/v1/forecast/sku/Product_0001",
                    json=forecast_payload,
                    timeout=60
                )
                
                api_results['/api/v1/forecast/sku'] = {
                    'status_code': response.status_code,
                    'response_time_ms': response.elapsed.total_seconds() * 1000,
                    'success': response.status_code == 200,
                    'forecast_generated': len(response.json().get('forecasts', [])) if response.status_code == 200 else 0
                }
                
                status = "✅" if response.status_code == 200 else "❌"
                print(f"  {status} POST /api/v1/forecast/sku: {response.status_code}")
                
            except Exception as e:
                api_results['/api/v1/forecast/sku'] = {
                    'error': str(e),
                    'success': False
                }
                print(f"  ❌ POST /api/v1/forecast/sku: {e}")
        
        self.results['tests']['api_endpoints'] = api_results
        
        # Overall API status
        successful_endpoints = sum(1 for result in api_results.values() if result.get('success'))
        total_endpoints = len(api_results)
        
        return successful_endpoints >= total_endpoints * 0.7  # 70% success rate
    
    def test_performance_benchmarks(self):
        """Test performance benchmarks"""
        print("⚡ Testing Performance Benchmarks...")
        
        benchmarks = {}
        
        try:
            # Data loading speed
            start_time = time.time()
            loader = DataLoader()
            data = loader.load_data()
            data_load_time = time.time() - start_time
            
            benchmarks['data_loading'] = {
                'records_per_second': len(data) / data_load_time,
                'total_time_seconds': data_load_time,
                'pass': data_load_time < 10  # Should load in under 10 seconds
            }
            
            # Model training speed
            start_time = time.time()
            sample_data = data.sample(n=5000, random_state=42)
            sample_data['month'] = sample_data['Date'].dt.month
            
            forecaster = GradientBoostingForecaster()
            forecaster.train(sample_data.dropna())
            training_time = time.time() - start_time
            
            benchmarks['model_training'] = {
                'samples_per_second': 5000 / training_time,
                'total_time_seconds': training_time,
                'pass': training_time < 60  # Should train in under 1 minute
            }
            
            # API response time (if available)
            if self.results['tests'].get('api_endpoints', {}).get('/health', {}).get('success'):
                response_time = self.results['tests']['api_endpoints']['/health']['response_time_ms']
                benchmarks['api_response'] = {
                    'response_time_ms': response_time,
                    'pass': response_time < 5000  # Should respond in under 5 seconds
                }
            
            self.results['tests']['performance'] = benchmarks
            
            # Print results
            for test_name, result in benchmarks.items():
                status = "✅" if result['pass'] else "❌"
                print(f"  {status} {test_name}: {result}")
            
            return all(result['pass'] for result in benchmarks.values())
            
        except Exception as e:
            self.results['tests']['performance'] = {
                'status': 'FAIL',
                'error': str(e)
            }
            print(f"  ❌ Performance Tests: {e}")
            return False
    
    def test_docker_readiness(self):
        """Test Docker deployment readiness"""
        print("🐳 Testing Docker Readiness...")
        
        docker_checks = {}
        
        # Check if Dockerfile exists
        docker_checks['dockerfile_exists'] = os.path.exists('Dockerfile')
        
        # Check if docker-compose.yml exists
        docker_checks['compose_exists'] = os.path.exists('docker-compose.yml')
        
        # Check if requirements.txt exists
        docker_checks['requirements_exists'] = os.path.exists('requirements.txt')
        
        # Check if models directory exists
        docker_checks['models_dir_exists'] = os.path.exists('models') or os.path.exists('smartstock_ai/models')
        
        self.results['tests']['docker_readiness'] = docker_checks
        
        for check, passed in docker_checks.items():
            status = "✅" if passed else "❌"
            print(f"  {status} {check}: {passed}")
        
        return all(docker_checks.values())
    
    def run_comprehensive_check(self):
        """Run all health checks"""
        print("🎯 SmartStockAI Comprehensive Health Check")
        print("=" * 60)
        
        tests = [
            ('Data Pipeline', self.test_data_pipeline),
            ('Model Training', self.test_model_training),
            ('API Endpoints', self.test_api_endpoints),
            ('Performance', self.test_performance_benchmarks),
            ('Docker Readiness', self.test_docker_readiness)
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            try:
                if test_func():
                    passed_tests += 1
            except Exception as e:
                print(f"  ❌ {test_name}: Unexpected error - {e}")
        
        # Overall status
        success_rate = passed_tests / total_tests
        
        if success_rate >= 0.8:
            self.results['overall_status'] = 'HEALTHY'
            status_emoji = "✅"
        elif success_rate >= 0.6:
            self.results['overall_status'] = 'WARNING'
            status_emoji = "⚠️"
        else:
            self.results['overall_status'] = 'CRITICAL'
            status_emoji = "❌"
        
        print("\n" + "=" * 60)
        print(f"{status_emoji} Overall System Status: {self.results['overall_status']}")
        print(f"📊 Tests Passed: {passed_tests}/{total_tests} ({success_rate:.1%})")
        
        # Save results
        with open('health_check_results.json', 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        print(f"📋 Detailed results saved to: health_check_results.json")
        
        return self.results

def main():
    """Run health check"""
    checker = SystemHealthChecker()
    results = checker.run_comprehensive_check()
    
    # Exit with appropriate code
    if results['overall_status'] == 'HEALTHY':
        sys.exit(0)
    elif results['overall_status'] == 'WARNING':
        sys.exit(1)
    else:
        sys.exit(2)

if __name__ == "__main__":
    main()