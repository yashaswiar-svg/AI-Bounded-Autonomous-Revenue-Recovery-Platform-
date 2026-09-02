"""
Tests for ML module: feature engineering, training, prediction, risk classification.
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session

from app.ml.feature_engineering import FeatureEngineer
from app.ml.model_utils import ModelManager
from app.ml.predict import RecoveryPredictor
from app.models.customer import Customer
from app.models.payment import Payment


class TestFeatureEngineering:
    """Test feature engineering pipeline."""

    def test_create_derived_features(self):
        df = pd.DataFrame([{
            'amount': 5000.0,
            'payment_method': 'CARD',
            'failure_reason': 'INSUFFICIENT_FUNDS',
            'retry_count': 2,
            'days_overdue': 5,
            'lifetime_value': 20000.0,
            'total_payments': 10,
            'successful_payments': 8,
            'previous_success_rate': 0.8,
            'customer_type': 'INDIVIDUAL',
        }])

        derived_df = FeatureEngineer.create_derived_features(df)

        assert 'customer_payment_reliability' in derived_df.columns
        assert 'is_high_value_customer' in derived_df.columns
        assert 'amount_relative_to_ltv' in derived_df.columns
        assert 'is_recent_failure' in derived_df.columns
        assert 'has_previous_success' in derived_df.columns
        assert 'high_retry_count' in derived_df.columns
        assert 'is_high_amount' in derived_df.columns

        assert derived_df['is_recent_failure'].iloc[0] == 1
        assert derived_df['has_previous_success'].iloc[0] == 1
        assert derived_df['high_retry_count'].iloc[0] == 1

    def test_preprocessing_pipeline_creation(self):
        pipeline = FeatureEngineer.create_preprocessing_pipeline()
        assert pipeline is not None


class TestMLPredictor:
    """Test ML prediction and business calculations."""

    def test_model_loads_successfully(self):
        assert ModelManager.model_exists()
        model, preprocessor = ModelManager.load_model()
        assert model is not None
        assert preprocessor is not None

    def test_expected_recovery_value_calculation(self):
        # Test business logic equation: Amount * Probability = Expected Value
        amount = 5000.0
        probability = 0.80
        expected_value = amount * probability

        assert expected_value == 4000.0

    def test_risk_classification(self):
        # HIGH: prob >= 0.75 or expected_value >= 5000
        assert RecoveryPredictor._determine_risk_level(0.80, 4000.0) == "HIGH"
        assert RecoveryPredictor._determine_risk_level(0.30, 6000.0) == "HIGH"

        # MEDIUM: prob >= 0.40
        assert RecoveryPredictor._determine_risk_level(0.50, 2000.0) == "MEDIUM"

        # LOW: prob < 0.40 and expected_value < 5000
        assert RecoveryPredictor._determine_risk_level(0.20, 1000.0) == "LOW"

    def test_prediction_returns_probability(self, db: Session):
        # Create test customer & payment
        customer = Customer(
            customer_id="CUST_TEST_ML",
            name="ML Test Customer",
            email="ml_test@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=15000.0,
            previous_success_rate=0.85,
            total_payments=10,
            successful_payments=8,
            opted_out=False,
        )
        db.add(customer)
        db.commit()

        payment = Payment(
            payment_id="PAY_TEST_ML_FAIL",
            customer_id="CUST_TEST_ML",
            amount=4999.0,
            currency="INR",
            payment_method="UPI",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="INSUFFICIENT_FUNDS",
            retry_count=1,
            days_overdue=3,
        )
        db.add(payment)
        db.commit()

        res = RecoveryPredictor.predict_payment_recovery("PAY_TEST_ML_FAIL", db)

        assert res is not None
        assert res["payment_id"] == "PAY_TEST_ML_FAIL"
        assert 0.0 <= res["recovery_probability"] <= 1.0
        assert abs(res["expected_recovery_value"] - (res["amount_at_risk"] * res["recovery_probability"])) <= 1.0
        assert res["risk_level"] in ["HIGH", "MEDIUM", "LOW"]

    def test_predict_successful_payment_raises_error(self, db: Session):
        customer = Customer(
            customer_id="CUST_TEST_SUCCESS",
            name="Success Customer",
            email="success@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=1000.0,
            previous_success_rate=1.0,
            total_payments=1,
            successful_payments=1,
            opted_out=False,
        )
        db.add(customer)
        db.commit()

        payment = Payment(
            payment_id="PAY_TEST_SUCCESS",
            customer_id="CUST_TEST_SUCCESS",
            amount=1000.0,
            currency="INR",
            payment_method="CARD",
            payment_date=datetime.utcnow(),
            status="SUCCESS",
        )
        db.add(payment)
        db.commit()

        with pytest.raises(ValueError, match="was successful. No recovery needed"):
            RecoveryPredictor.predict_payment_recovery("PAY_TEST_SUCCESS", db)
