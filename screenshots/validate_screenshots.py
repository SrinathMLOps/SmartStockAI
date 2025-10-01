"""
Screenshot validation and organization script for SmartStockAI documentation
"""
import os
from pathlib import Path

def check_screenshots():
    """Check which screenshots are present and which are missing"""
    
    required_screenshots = [
        "system_overview.png",
        "model_performance.png", 
        "finops_analytics.png",
        "api_testing.png",
        "data_analytics.png"
    ]
    
    screenshots_dir = Path("screenshots")
    
    print("📸 SmartStockAI Screenshot Validation")
    print("=" * 50)
    
    present = []
    missing = []
    
    for screenshot in required_screenshots:
        filepath = screenshots_dir / screenshot
        if filepath.exists():
            # Check file size
            size = filepath.stat().st_size
            size_mb = size / (1024 * 1024)
            present.append((screenshot, size_mb))
            print(f"✅ {screenshot} - {size_mb:.2f} MB")
        else:
            missing.append(screenshot)
            print(f"❌ {screenshot} - MISSING")
    
    print("\n" + "=" * 50)
    print(f"📊 Summary: {len(present)}/{len(required_screenshots)} screenshots ready")
    
    if missing:
        print(f"\n🚨 Missing Screenshots ({len(missing)}):")
        for screenshot in missing:
            print(f"   - {screenshot}")
        
        print(f"\n💡 Instructions:")
        print(f"   1. Open your dashboard: http://localhost:8501")
        print(f"   2. Navigate to each tab and take screenshots")
        print(f"   3. Save with exact filenames listed above")
        print(f"   4. Run this script again to validate")
    
    if present:
        print(f"\n✅ Ready Screenshots ({len(present)}):")
        for screenshot, size in present:
            print(f"   - {screenshot} ({size:.2f} MB)")
    
    # Check for placeholder files
    placeholders = list(screenshots_dir.glob("PLACEHOLDER_*.txt"))
    if placeholders:
        print(f"\n📝 Placeholder files found ({len(placeholders)}):")
        for placeholder in placeholders:
            print(f"   - {placeholder.name}")
        print("   💡 These can be deleted once real screenshots are added")
    
    return len(missing) == 0

def organize_screenshots():
    """Organize and rename screenshots if needed"""
    screenshots_dir = Path("screenshots")
    
    # Common screenshot naming patterns to look for
    patterns = {
        "system": "system_overview.png",
        "overview": "system_overview.png", 
        "model": "model_performance.png",
        "performance": "model_performance.png",
        "finops": "finops_analytics.png",
        "cost": "finops_analytics.png",
        "api": "api_testing.png",
        "testing": "api_testing.png",
        "data": "data_analytics.png",
        "analytics": "data_analytics.png"
    }
    
    print("\n🔧 Organizing Screenshots...")
    
    # Look for files that might need renaming
    for file in screenshots_dir.glob("*.png"):
        filename_lower = file.name.lower()
        
        for pattern, target_name in patterns.items():
            if pattern in filename_lower and file.name != target_name:
                target_path = screenshots_dir / target_name
                if not target_path.exists():
                    print(f"📝 Renaming {file.name} → {target_name}")
                    file.rename(target_path)
                    break

def create_screenshot_guide():
    """Create a quick reference guide for taking screenshots"""
    
    guide = """
# 📸 Quick Screenshot Guide

## 🚀 Dashboard URLs
- Main Dashboard: http://localhost:8501
- API Docs: http://localhost:8003/docs

## 📋 Screenshot Checklist

### 1. System Overview (system_overview.png)
- [ ] Navigate to "System Overview" tab
- [ ] Ensure all 4 status cards show GREEN/READY
- [ ] API Status: Healthy ✅
- [ ] GB Model: Ready ✅  
- [ ] LSTM Model: Ready ✅
- [ ] Anomaly Det.: Active ✅
- [ ] Capture full interface

### 2. Model Performance (model_performance.png)  
- [ ] Navigate to "Model Performance" tab
- [ ] Scroll to show all 3 models
- [ ] All models show "Trained: Yes" and "Loaded: Yes"
- [ ] Accuracy metrics visible for each model
- [ ] Capture complete performance data

### 3. FinOps Analytics (finops_analytics.png)
- [ ] Navigate to "FinOps Analytics" tab  
- [ ] Cost summary showing £638.19 total
- [ ] ROI showing 8716.6% average
- [ ] Cost trends chart visible
- [ ] All financial metrics loaded

### 4. API Testing (api_testing.png)
- [ ] Navigate to "API Testing" tab
- [ ] Health check showing "healthy" status
- [ ] Test form with dropdowns populated
- [ ] Interface ready for testing
- [ ] All sections visible

### 5. Data Analytics (data_analytics.png)
- [ ] Navigate to "Data Analytics" tab
- [ ] Dataset showing 1,038,106 records
- [ ] Product count: 2,160
- [ ] Warehouse count: 4  
- [ ] Data quality indicators visible

## 💡 Pro Tips
- Use F11 for full-screen browser
- 100% zoom level for consistency
- Hide bookmarks bar for clean look
- Wait for all data to load before capturing
- Use PNG format for best quality

## ✅ Validation
Run: python screenshots/validate_screenshots.py
"""
    
    with open("screenshots/SCREENSHOT_GUIDE.md", "w") as f:
        f.write(guide)
    
    print("📖 Created SCREENSHOT_GUIDE.md")

def main():
    """Main function to run screenshot validation"""
    
    # Create screenshots directory if it doesn't exist
    os.makedirs("screenshots", exist_ok=True)
    
    # Check current status
    all_ready = check_screenshots()
    
    # Organize any existing screenshots
    organize_screenshots()
    
    # Create quick guide
    create_screenshot_guide()
    
    if all_ready:
        print("\n🎉 All screenshots ready! Your documentation is complete.")
        print("📖 Ready to update README.md with working screenshot links.")
    else:
        print("\n📸 Take the missing screenshots to complete your documentation.")
        print("📖 See SCREENSHOT_GUIDE.md for detailed instructions.")

if __name__ == "__main__":
    main()