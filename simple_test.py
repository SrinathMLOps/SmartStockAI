"""
Simple test to check what's working
"""
import sys
import os

print("🔍 SmartStockAI Simple Test")
print("=" * 40)

# Test 1: Check Python
print(f"✅ Python version: {sys.version}")
print(f"✅ Current directory: {os.getcwd()}")

# Test 2: Check if we can import basic modules
try:
    import pandas as pd
    print("✅ Pandas available")
except ImportError:
    print("❌ Pandas not available")

try:
    import numpy as np
    print("✅ Numpy available")
except ImportError:
    print("❌ Numpy not available")

try:
    import sklearn
    print("✅ Scikit-learn available")
except ImportError:
    print("❌ Scikit-learn not available")

# Test 3: Check if dataset exists
if os.path.exists("dataset/archive (1)/Historical Product Demand.csv"):
    print("✅ Dataset found")
else:
    print("❌ Dataset not found")

# Test 4: Try to load data
print("\n🔍 Testing data loading...")
try:
    sys.path.append('.')
    from smartstock_ai.data.loader import DataLoader
    
    loader = DataLoader()
    data = loader.load_data()
    print(f"✅ Data loaded: {len(data):,} records")
    
except Exception as e:
    print(f"❌ Data loading failed: {e}")

# Test 5: Check ports
print("\n🔍 Testing network...")
try:
    import socket
    
    # Test if port 8000 is available
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 8000))
    if result == 0:
        print("✅ Port 8000 is in use (API might be running)")
    else:
        print("❌ Port 8000 is free (API not running)")
    sock.close()
    
    # Test if port 8501 is available
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 8501))
    if result == 0:
        print("✅ Port 8501 is in use (Dashboard might be running)")
    else:
        print("❌ Port 8501 is free (Dashboard not running)")
    sock.close()
    
except Exception as e:
    print(f"❌ Network test failed: {e}")

print("\n" + "=" * 40)
print("Test completed!")