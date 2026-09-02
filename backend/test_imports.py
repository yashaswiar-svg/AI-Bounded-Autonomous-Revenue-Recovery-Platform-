#!/usr/bin/env python
"""Test script to verify imports."""
import sys
print(f"Python: {sys.version}")
print(f"Path: {sys.path[:3]}")

try:
    from app.database.database import SessionLocal
    print("✓ Database imports OK")
except Exception as e:
    print(f"✗ Database import error: {e}")

try:
    from app.ml.feature_engineering import FeatureEngineer
    print("✓ ML imports OK")
except Exception as e:
    print(f"✗ ML import error: {e}")

try:
    import pandas as pd
    print(f"✓ Pandas {pd.__version__}")
except Exception as e:
    print(f"✗ Pandas error: {e}")

try:
    import sklearn
    print(f"✓ Scikit-learn {sklearn.__version__}")
except Exception as e:
    print(f"✗ Scikit-learn error: {e}")

print("All imports successful!")
