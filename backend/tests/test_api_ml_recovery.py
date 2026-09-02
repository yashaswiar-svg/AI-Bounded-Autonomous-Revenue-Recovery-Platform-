"""
Tests for ML and Recovery Analysis API Endpoints.
"""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase


class TestMLAndRecoveryAPIs:
    """Test suite for /api/ml and /api/recovery endpoints."""

    def test_get_model_info(self, client: TestClient):
        response = client.get("/api/ml/model-info")
        assert response.status_code == 200
        data = response.json()
        assert data["model"] == "RandomForestClassifier"
        assert "version" in data
        assert "accuracy" in data
        assert "f1_score" in data
        assert "roc_auc" in data

    def test_get_feature_importance(self, client: TestClient):
        response = client.get("/api/ml/feature-importance")
        assert response.status_code == 200
        data = response.json()
        assert "features" in data
        assert len(data["features"]) > 0
        # Verify descending order
        importances = [f["importance"] for f in data["features"]]
        assert importances == sorted(importances, reverse=True)

    def test_predict_single_failed_payment(self, client: TestClient, db: Session):
        # Create customer & failed payment
        customer = Customer(
            customer_id="CUST_API_PRED",
            name="API Pred Customer",
            email="api_pred@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=5000.0,
            previous_success_rate=0.7,
            total_payments=5,
            successful_payments=3,
            opted_out=False,
        )
        db.add(customer)

        payment = Payment(
            payment_id="PAY_API_PRED_FAIL",
            customer_id="CUST_API_PRED",
            amount=2500.0,
            currency="INR",
            payment_method="UPI",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="NETWORK_ERROR",
            retry_count=1,
            days_overdue=2,
        )
        db.add(payment)
        db.commit()

        response = client.post("/api/ml/predict", json={"payment_id": "PAY_API_PRED_FAIL"})
        assert response.status_code == 200
        data = response.json()

        assert data["payment_id"] == "PAY_API_PRED_FAIL"
        assert data["amount_at_risk"] == 2500.0
        assert 0.0 <= data["recovery_probability"] <= 1.0
        assert "expected_recovery_value" in data
        assert data["risk_level"] in ["HIGH", "MEDIUM", "LOW"]

    def test_predict_success_payment_returns_400(self, client: TestClient, db: Session):
        customer = Customer(
            customer_id="CUST_API_SUCCESS",
            name="API Success Customer",
            email="api_success@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=1000.0,
            previous_success_rate=1.0,
            total_payments=1,
            successful_payments=1,
            opted_out=False,
        )
        db.add(customer)

        payment = Payment(
            payment_id="PAY_API_SUCCESS",
            customer_id="CUST_API_SUCCESS",
            amount=1000.0,
            currency="INR",
            payment_method="CARD",
            payment_date=datetime.utcnow(),
            status="SUCCESS",
        )
        db.add(payment)
        db.commit()

        response = client.post("/api/ml/predict", json={"payment_id": "PAY_API_SUCCESS"})
        assert response.status_code == 400
        data = response.json()
        assert "No recovery needed" in data["detail"]

    def test_analyze_failed_payments_and_duplicate_prevention(self, client: TestClient, db: Session):
        # Create test data
        customer = Customer(
            customer_id="CUST_ANALYZE",
            name="Analyze Customer",
            email="analyze@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=12000.0,
            previous_success_rate=0.8,
            total_payments=10,
            successful_payments=8,
            opted_out=False,
        )
        db.add(customer)

        payment = Payment(
            payment_id="PAY_ANALYZE_FAIL",
            customer_id="CUST_ANALYZE",
            amount=6000.0,
            currency="INR",
            payment_method="CARD",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="CARD_EXPIRED",
            retry_count=1,
            days_overdue=4,
        )
        db.add(payment)
        db.commit()

        # First analyze call
        resp1 = client.post("/api/recovery/analyze")
        assert resp1.status_code == 200
        data1 = resp1.json()
        assert data1["payments_analyzed"] >= 1
        assert data1["recovery_cases_created"] >= 1

        # Second analyze call (idempotent - no duplicate cases created)
        resp2 = client.post("/api/recovery/analyze")
        assert resp2.status_code == 200
        data2 = resp2.json()
        assert data2["recovery_cases_created"] == 0

    def test_get_recovery_opportunities(self, client: TestClient, db: Session):
        # Ensure recovery cases exist by running analyze
        client.post("/api/recovery/analyze")

        response = client.get("/api/recovery/opportunities")
        assert response.status_code == 200
        data = response.json()

        assert "opportunities" in data
        assert "total" in data
        assert "pages" in data

        if len(data["opportunities"]) > 1:
            # Check sorted by expected_recovery_value DESC
            expected_vals = [opp["expected_recovery_value"] for opp in data["opportunities"]]
            assert expected_vals == sorted(expected_vals, reverse=True)

    def test_get_recovery_opportunities_filter_by_risk(self, client: TestClient, db: Session):
        client.post("/api/recovery/analyze")

        response = client.get("/api/recovery/opportunities?risk_level=HIGH")
        assert response.status_code == 200
        data = response.json()

        for opp in data["opportunities"]:
            assert opp["risk_level"] == "HIGH"

    def test_get_case_details(self, client: TestClient, db: Session):
        customer = Customer(
            customer_id="CUST_CASE_DETAIL",
            name="Case Detail Customer",
            email="casedetail@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=10000.0,
            previous_success_rate=0.75,
            total_payments=8,
            successful_payments=6,
            opted_out=False,
        )
        db.add(customer)

        payment = Payment(
            payment_id="PAY_CASE_DETAIL_FAIL",
            customer_id="CUST_CASE_DETAIL",
            amount=4500.0,
            currency="INR",
            payment_method="CARD",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="CARD_EXPIRED",
            retry_count=1,
            days_overdue=3,
        )
        db.add(payment)
        db.commit()

        client.post("/api/recovery/analyze")

        # Get first case from DB
        case = db.query(RecoveryCase).first()
        assert case is not None

        response = client.get(f"/api/recovery/opportunities/{case.case_id}")
        assert response.status_code == 200
        data = response.json()

        assert data["case_id"] == case.case_id
        assert "payment" in data
        assert "customer" in data
        assert "recovery" in data
        assert data["recovery"]["diagnosis"] is None
        assert data["recovery"]["recommended_action"] is None

    def test_get_revenue_summary(self, client: TestClient, db: Session):
        client.post("/api/recovery/analyze")

        response = client.get("/api/recovery/revenue-summary")
        assert response.status_code == 200
        data = response.json()

        assert "total_revenue_at_risk" in data
        assert "expected_recovery" in data
        assert "high_risk_revenue" in data
        assert "medium_risk_revenue" in data
        assert "low_risk_revenue" in data
        assert "number_of_cases" in data
