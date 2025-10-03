"""
Start MLflow tracking server.
"""
import subprocess
import sys

print("Starting MLflow tracking server...")
print("Access UI at: http://localhost:5000")
print("Press Ctrl+C to stop")

try:
    subprocess.run([
        sys.executable, "-m", "mlflow", "ui",
        "--host", "0.0.0.0",
        "--port", "5000"
    ])
except KeyboardInterrupt:
    print("\nMLflow server stopped")
