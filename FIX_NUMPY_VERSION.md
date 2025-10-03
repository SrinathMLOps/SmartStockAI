# NumPy Version Fix

## Issue
The project requires NumPy >= 1.25.2 for compatibility with SciPy and scikit-learn.

## Quick Fix

### Option 1: Upgrade NumPy (Recommended)
```bash
pip install --upgrade numpy>=1.25.2 scipy>=1.11.0
```

### Option 2: Reinstall All Dependencies
```bash
pip install -r requirements.txt --upgrade
```

### Option 3: Fresh Virtual Environment
```bash
# Create new venv
python -m venv venv_new
venv_new\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Updated Requirements
The `requirements.txt` has been updated to specify:
- `numpy>=1.25.2` (was 1.24.0)
- `scipy>=1.11.0` (added)

## What Was Fixed
1. Removed scipy dependency from performance_monitor.py
2. Implemented scipy-free KS test
3. Updated requirements.txt with correct versions
4. Fixed test assertions for numpy bool types

## Verification
After upgrading, run:
```bash
python -m pytest tests/test_performance_monitor.py -v
python -m pytest tests/test_data_models.py tests/test_features.py -v
```

All tests should pass! ✅
