"""
Prediction utilities for recovery probability estimation.
"""

import pandas as pd
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from app.database.database import SessionLocal
from app.models.customer import Customer
from app.models.payment import Payment
from app.ml.feature_engineering import FeatureEngineer
from app.ml.model_utils import ModelManager


class RecoveryPredictor:
    """Handles recovery probability predictions."""
    
    @staticmethod
    def predict_payment_recovery(
        payment_id: str,
        db: Session
    ) -> Optional[Dict[str, Any]]:
        """
        Predict recovery probability for a single failed payment.
        
        Args:
            payment_id: Payment ID to predict
            db: Database session
            
        Returns:
            Dictionary with prediction results or None if not applicable
        """
        # Load model
        try:
            model, preprocessor = ModelManager.load_model()
        except FileNotFoundError as e:
            raise Exception(f"Model not available: {str(e)}")
        
        # Get payment with customer info
        payment = db.query(Payment).filter(
            Payment.payment_id == payment_id
        ).first()
        
        if not payment:
            raise ValueError(f"Payment {payment_id} not found")
        
        # Check if payment is failed (only failed payments need recovery)
        if payment.status == 'SUCCESS':
            raise ValueError(f"Payment {payment_id} was successful. No recovery needed.")
        
        # Get customer info
        customer = db.query(Customer).filter(
            Customer.customer_id == payment.customer_id
        ).first()
        
        if not customer:
            raise ValueError(f"Customer {payment.customer_id} not found")
        
        # Create feature vector
        feature_data = pd.DataFrame([{
            'amount': payment.amount,
            'payment_method': payment.payment_method,
            'failure_reason': payment.failure_reason,
            'retry_count': payment.retry_count,
            'days_overdue': payment.days_overdue,
            'lifetime_value': customer.lifetime_value,
            'total_payments': customer.total_payments,
            'successful_payments': customer.successful_payments,
            'previous_success_rate': customer.previous_success_rate,
            'customer_type': customer.customer_type,
        }])
        
        # Create derived features
        feature_data = FeatureEngineer.create_derived_features(feature_data)
        
        # Select required features
        X = feature_data[FeatureEngineer.ALL_FEATURES]
        
        # Predict
        y_pred = model.predict(X)[0]
        y_pred_proba = model.predict_proba(X)[0]
        
        recovery_probability = float(y_pred_proba[1])  # Probability of class 1 (recovered)
        expected_recovery_value = payment.amount * recovery_probability
        
        # Determine risk level
        risk_level = RecoveryPredictor._determine_risk_level(
            recovery_probability,
            expected_recovery_value,
            high_value_threshold=5000
        )
        
        return {
            'payment_id': payment_id,
            'amount_at_risk': payment.amount,
            'recovery_probability': round(recovery_probability, 4),
            'expected_recovery_value': round(expected_recovery_value, 2),
            'risk_level': risk_level,
            'predicted_class': int(y_pred),
        }
    
    @staticmethod
    def predict_batch_payments(
        db: Session,
        status: str = 'FAILED'
    ) -> list:
        """
        Predict recovery for all failed payments that don't have recovery cases.
        
        Args:
            db: Database session
            status: Payment status to filter (default: FAILED)
            
        Returns:
            List of predictions
        """
        # Load model
        try:
            model, preprocessor = ModelManager.load_model()
        except FileNotFoundError as e:
            raise Exception(f"Model not available: {str(e)}")
        
        # Get failed payments without recovery cases
        from app.models.recovery_case import RecoveryCase
        
        failed_payments = db.query(Payment).filter(
            Payment.status == status
        ).outerjoin(RecoveryCase).filter(
            RecoveryCase.id.is_(None)  # No recovery case yet
        ).all()
        
        if not failed_payments:
            return []
        
        # Build feature dataframe
        features_list = []
        for payment in failed_payments:
            customer = db.query(Customer).filter(
                Customer.customer_id == payment.customer_id
            ).first()
            
            if not customer:
                continue
            
            features_list.append({
                'payment_id': payment.payment_id,
                'amount': payment.amount,
                'payment_method': payment.payment_method,
                'failure_reason': payment.failure_reason,
                'retry_count': payment.retry_count,
                'days_overdue': payment.days_overdue,
                'lifetime_value': customer.lifetime_value,
                'total_payments': customer.total_payments,
                'successful_payments': customer.successful_payments,
                'previous_success_rate': customer.previous_success_rate,
                'customer_type': customer.customer_type,
            })
        
        if not features_list:
            return []
        
        X_df = pd.DataFrame(features_list)
        payment_ids = X_df['payment_id'].values
        
        # Create derived features
        X_df = FeatureEngineer.create_derived_features(X_df)
        X = X_df[FeatureEngineer.ALL_FEATURES]
        
        # Batch predict
        y_pred = model.predict(X)
        y_pred_proba = model.predict_proba(X)
        
        predictions = []
        for i, payment_id in enumerate(payment_ids):
            recovery_probability = float(y_pred_proba[i, 1])
            amount = X_df.iloc[i]['amount']
            expected_recovery_value = amount * recovery_probability
            
            risk_level = RecoveryPredictor._determine_risk_level(
                recovery_probability,
                expected_recovery_value,
                high_value_threshold=5000
            )
            
            predictions.append({
                'payment_id': payment_id,
                'amount_at_risk': amount,
                'recovery_probability': round(recovery_probability, 4),
                'expected_recovery_value': round(expected_recovery_value, 2),
                'risk_level': risk_level,
            })
        
        return predictions
    
    @staticmethod
    def _determine_risk_level(
        recovery_probability: float,
        expected_recovery_value: float,
        high_value_threshold: float = 5000
    ) -> str:
        """
        Determine risk level based on recovery probability and expected value.
        
        Args:
            recovery_probability: Probability of recovery (0-1)
            expected_recovery_value: Expected recovery value
            high_value_threshold: Threshold for high-value classification
            
        Returns:
            Risk level: HIGH, MEDIUM, or LOW
        """
        # HIGH: high probability OR high value
        if recovery_probability >= 0.75 or expected_recovery_value >= high_value_threshold:
            return "HIGH"
        
        # MEDIUM: moderate probability
        if recovery_probability >= 0.40:
            return "MEDIUM"
        
        # LOW: low probability
        return "LOW"
    
    @staticmethod
    def get_feature_importance() -> list:
        """
        Get feature importance rankings from trained model.
        
        Returns:
            List of features sorted by importance (descending)
        """
        try:
            model, preprocessor = ModelManager.load_model()
        except FileNotFoundError:
            return []
        
        model_obj = model.named_steps['model']
        feature_names = FeatureEngineer.get_feature_names_after_preprocessing(
            model.named_steps['preprocessor']
        )
        
        importances = model_obj.feature_importances_
        
        # Sort by importance
        feature_importance = [
            {'feature': name, 'importance': float(importance)}
            for name, importance in zip(feature_names, importances)
        ]
        
        feature_importance.sort(key=lambda x: x['importance'], reverse=True)
        
        return feature_importance
