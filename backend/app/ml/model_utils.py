"""
Model utilities for loading, saving, and managing ML models.
Handles model versioning and metadata management.
"""

import os
import json
import joblib
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path


MODEL_DIR = Path(__file__).parent
MODEL_FILE = MODEL_DIR / "model.joblib"
METADATA_FILE = MODEL_DIR / "model_metadata.json"
PREPROCESSOR_FILE = MODEL_DIR / "preprocessor.joblib"

MODEL_VERSION = "1.0.0"


class ModelManager:
    """Manages model loading, saving, and metadata."""
    
    @staticmethod
    def save_model(model, preprocessor, metadata: Dict[str, Any]) -> None:
        """
        Save trained model, preprocessor, and metadata.
        
        Args:
            model: Trained scikit-learn model
            preprocessor: Fitted ColumnTransformer
            metadata: Dictionary with model metrics and info
        """
        # Add version and timestamp
        metadata['version'] = MODEL_VERSION
        metadata['saved_at'] = datetime.now().isoformat()
        
        # Save model
        joblib.dump(model, MODEL_FILE)
        print(f"✓ Model saved to {MODEL_FILE}")
        
        # Save preprocessor
        joblib.dump(preprocessor, PREPROCESSOR_FILE)
        print(f"✓ Preprocessor saved to {PREPROCESSOR_FILE}")
        
        # Save metadata
        with open(METADATA_FILE, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"✓ Metadata saved to {METADATA_FILE}")
    
    @staticmethod
    def load_model():
        """
        Load trained model and preprocessor.
        
        Returns:
            Tuple of (model, preprocessor)
            
        Raises:
            FileNotFoundError: If model files not found
        """
        if not MODEL_FILE.exists() or not PREPROCESSOR_FILE.exists():
            raise FileNotFoundError(
                f"Model files not found at {MODEL_DIR}/. "
                "Run 'python -m app.ml.train' to train the model."
            )
        
        model = joblib.load(MODEL_FILE)
        preprocessor = joblib.load(PREPROCESSOR_FILE)
        
        return model, preprocessor
    
    @staticmethod
    def load_metadata() -> Dict[str, Any]:
        """
        Load model metadata.
        
        Returns:
            Dictionary with model metadata
            
        Raises:
            FileNotFoundError: If metadata file not found
        """
        if not METADATA_FILE.exists():
            raise FileNotFoundError(f"Metadata file not found at {METADATA_FILE}")
        
        with open(METADATA_FILE, 'r') as f:
            metadata = json.load(f)
        
        return metadata
    
    @staticmethod
    def get_model_info() -> Dict[str, Any]:
        """
        Get model information for API response.
        
        Returns:
            Dictionary with model info
        """
        try:
            metadata = ModelManager.load_metadata()
            return {
                "model": "RandomForestClassifier",
                "version": metadata.get('version', MODEL_VERSION),
                "training_records": metadata.get('training_records', 0),
                "test_records": metadata.get('test_records', 0),
                "accuracy": round(metadata.get('accuracy', 0), 4),
                "precision": round(metadata.get('precision', 0), 4),
                "recall": round(metadata.get('recall', 0), 4),
                "f1_score": round(metadata.get('f1_score', 0), 4),
                "roc_auc": round(metadata.get('roc_auc', 0), 4),
                "saved_at": metadata.get('saved_at', 'Unknown'),
            }
        except FileNotFoundError:
            return {
                "error": "ML model not trained. Run 'python -m app.ml.train' first."
            }
    
    @staticmethod
    def model_exists() -> bool:
        """Check if model files exist."""
        return MODEL_FILE.exists() and PREPROCESSOR_FILE.exists()
