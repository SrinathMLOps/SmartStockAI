"""
Setup script for SmartStockAI
"""
from setuptools import setup, find_packages

setup(
    name="smartstock_ai",
    version="1.0.0",
    description="AI-powered demand forecasting for UK logistics",
    packages=find_packages(),
    install_requires=[
        "pandas>=1.5.0",
        "numpy>=1.24.0",
        "scikit-learn>=1.3.0",
        "xgboost>=1.7.0",
        "lightgbm>=3.3.0",
        "joblib>=1.3.0",
        "python-dotenv>=1.0.0",
        "pytest>=7.4.0",
        "matplotlib>=3.7.0",
        "fastapi>=0.100.0",
        "uvicorn>=0.23.0",
        "streamlit>=1.28.0",
        "plotly>=5.15.0",
        "requests>=2.31.0"
    ],
    python_requires=">=3.8",
)