"""
Quick test script to validate our data loader with the actual dataset
"""
import sys
sys.path.append('.')

from smartstock_ai.data.loader import DataLoader, DataQualityChecker

def main():
    """Test the data loader with actual dataset"""
    print("Testing SmartStockAI Data Loader...")
    print("=" * 50)
    
    # Initialize loader
    loader = DataLoader()
    
    # Load data
    print("Loading dataset...")
    data = loader.load_data()
    
    # Get summary
    print("\nDataset Summary:")
    summary = loader.get_data_summary()
    
    print(f"Total Records: {summary['total_records']:,}")
    print(f"Date Range: {summary['date_range']['start']} to {summary['date_range']['end']}")
    print(f"Unique Products: {summary['unique_products']:,}")
    print(f"Unique Warehouses: {summary['unique_warehouses']}")
    print(f"Unique Categories: {summary['unique_categories']}")
    
    print(f"\nDemand Statistics:")
    print(f"  Mean: {summary['demand_stats']['mean']:.2f}")
    print(f"  Median: {summary['demand_stats']['median']:.2f}")
    print(f"  Std Dev: {summary['demand_stats']['std']:.2f}")
    print(f"  Min: {summary['demand_stats']['min']:.2f}")
    print(f"  Max: {summary['demand_stats']['max']:.2f}")
    
    print(f"\nWarehouses: {', '.join(summary['warehouses'])}")
    
    # Data quality checks
    print("\nData Quality Analysis:")
    print("-" * 30)
    
    # Missing values
    missing_stats = DataQualityChecker.check_missing_values(data)
    print("Missing Values:")
    for col, stats in missing_stats.items():
        if stats['count'] > 0:
            print(f"  {col}: {stats['count']} ({stats['percentage']:.2f}%)")
    
    # Outliers
    outlier_stats = DataQualityChecker.detect_outliers(data)
    print(f"\nOutliers in Order_Demand:")
    print(f"  Count: {outlier_stats['outlier_count']} ({outlier_stats['outlier_percentage']:.2f}%)")
    print(f"  Bounds: {outlier_stats['bounds']['lower']:.2f} - {outlier_stats['bounds']['upper']:.2f}")
    
    # Sample product analysis
    print("\nSample Product Analysis:")
    print("-" * 30)
    sample_products = data['Product_Code'].unique()[:3]
    
    for product in sample_products:
        product_data = loader.get_product_data(product)
        print(f"\n{product}:")
        print(f"  Records: {len(product_data)}")
        print(f"  Warehouses: {', '.join(product_data['Warehouse'].unique())}")
        print(f"  Date Range: {product_data['Date'].min().strftime('%Y-%m-%d')} to {product_data['Date'].max().strftime('%Y-%m-%d')}")
        print(f"  Avg Demand: {product_data['Order_Demand'].mean():.2f}")
    
    print("\n" + "=" * 50)
    print("Data loading test completed successfully!")

if __name__ == "__main__":
    main()