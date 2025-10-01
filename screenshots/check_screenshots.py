"""
Simple screenshot validation for SmartStockAI
"""
import os
from pathlib import Path

def check_screenshots():
    """Check screenshot status"""
    
    required = [
        "system_overview.png",
        "model_performance.png", 
        "finops_analytics.png",
        "api_testing.png",
        "data_analytics.png"
    ]
    
    screenshots_dir = Path("screenshots")
    
    print("SmartStockAI Screenshot Status")
    print("=" * 40)
    
    all_present = True
    
    for screenshot in required:
        filepath = screenshots_dir / screenshot
        if filepath.exists():
            size = filepath.stat().st_size / (1024 * 1024)
            print(f"✓ {screenshot} - {size:.2f} MB")
        else:
            print(f"✗ {screenshot} - MISSING")
            all_present = False
    
    print("=" * 40)
    
    if all_present:
        print("SUCCESS: All screenshots ready!")
        print("Your documentation is complete.")
    else:
        print("Some screenshots are missing.")
    
    return all_present

if __name__ == "__main__":
    check_screenshots()