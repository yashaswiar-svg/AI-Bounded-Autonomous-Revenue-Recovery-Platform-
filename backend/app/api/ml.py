"""
ML model API endpoints.
Provides access to model information, predictions, and feature importance.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.schemas import (
    MLModelInfoResponse,
    FeatureImportanceResponse,
    FeatureImportanceItem,
    PredictionRequest,
    PredictionResponse,
)
from app.ml.model_utils import ModelManager
from app.ml.predict import RecoveryPredictor


router = APIRouter(prefix="/api/ml", tags=["ML Model"])


@router.get("/model-info", response_model=MLModelInfoResponse)
async def get_model_info():
    """
    Get ML model information and performance metrics.
    
    Returns:
        Model metadata including version and performance metrics
    """
    try:
        info = ModelManager.get_model_info()
        
        if 'error' in info:
            raise HTTPException(status_code=503, detail=info['error'])
        
        return MLModelInfoResponse(**info)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/feature-importance", response_model=FeatureImportanceResponse)
async def get_feature_importance():
    """
    Get feature importance rankings from the trained model.
    
    Returns:
        List of features sorted by importance (descending)
    """
    try:
        features = RecoveryPredictor.get_feature_importance()
        
        if not features:
            raise HTTPException(
                status_code=503,
                detail="ML model not trained. Run 'python -m app.ml.train' first."
            )
        
        return FeatureImportanceResponse(
            features=[FeatureImportanceItem(**f) for f in features],
            total_features=len(features)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict", response_model=PredictionResponse)
async def predict_recovery(
    request: PredictionRequest,
    db: Session = Depends(get_db)
):
    """
    Predict recovery probability for a single failed payment.
    
    Args:
        request: PredictionRequest with payment_id
        db: Database session
        
    Returns:
        Prediction result with recovery probability and expected recovery value
    """
    try:
        result = RecoveryPredictor.predict_payment_recovery(request.payment_id, db)
        return PredictionResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict-batch", response_model=dict)
async def predict_batch(db: Session = Depends(get_db)):
    """
    Predict recovery probability for all failed payments without existing recovery cases.
    
    Returns:
        Batch prediction results
    """
    try:
        predictions = RecoveryPredictor.predict_batch_payments(db)
        
        return {
            "predictions": [PredictionResponse(**p) for p in predictions],
            "total": len(predictions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
