"""
Phase 5 Security, Idempotency, Health, and End-to-End Acceptance Pytest Suite.
"""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase
from app.models.audit_log import AuditLog
from app.agents.agent_orchestrator import AgentOrchestrator


class TestPhase5SecurityAndE2E:

    def test_health_and_readiness_endpoints(self, client: TestClient):
        """Verify GET /health and GET /ready return status 200 and healthy status."""
        res_health = client.get("/health")
        assert res_health.status_code == 200
        data_health = res_health.json()
        assert data_health["status"] == "healthy"
        assert data_health["database"] == "healthy"

        res_ready = client.get("/ready")
        assert res_ready.status_code == 200
        data_ready = res_ready.json()
        assert data_ready["status"] == "healthy"

    def test_security_headers_present(self, client: TestClient):
        """Verify security headers are attached to all API responses."""
        res = client.get("/health")
        assert res.headers.get("X-Content-Type-Options") == "nosniff"
        assert res.headers.get("X-Frame-Options") == "DENY"
        assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"

    def test_idempotency_duplicate_execution_conflict(self, client: TestClient, db: Session):
        """Verify executing an already RECOVERED case returns HTTP 409 CONFLICT."""
        cust = Customer(customer_id="CUST-IDEM-01", name="Idem Test", email="idem@test.com")
        db.add(cust)
        db.commit()

        pmt = Payment(
            payment_id="PMT-IDEM-01",
            customer_id=cust.customer_id,
            amount=4999.0,
            payment_method="CREDIT_CARD",
            status="SUCCESS",
            failure_reason="INSUFFICIENT_FUNDS",
            payment_date=datetime.utcnow()
        )
        db.add(pmt)
        db.commit()

        case_id = "RR-IDEM-999"
        case = RecoveryCase(
            case_id=case_id,
            customer_id=cust.customer_id,
            payment_id=pmt.id,
            amount_at_risk=4999.0,
            status="RECOVERED",
            risk_level="HIGH",
            recovery_probability=0.85,
            expected_recovery_value=4249.15,
            created_at=datetime.utcnow()
        )
        db.add(case)
        db.commit()

        # Run recovery on RECOVERED case -> 409 Conflict
        res = client.post(f"/api/recovery/cases/{case_id}/run")
        assert res.status_code == 409
        assert "already been completed" in res.json()["detail"]

        # Run single step on RECOVERED case -> 409 Conflict
        res_step = client.post(f"/api/recovery/cases/{case_id}/next-action")
        assert res_step.status_code == 409

    def test_end_to_end_recovery_lifecycle(self, client: TestClient, db: Session):
        """
        Complete E2E Acceptance Test:
        Payment Failure -> Case -> Diagnosis -> Recommendation -> Policy Check -> Execution -> Recovery -> Audit Event.
        """
        cust = Customer(customer_id="CUST-E2E-100", name="E2E Customer", email="e2e@test.com", total_payments=5, successful_payments=5)
        db.add(cust)
        db.commit()

        pmt = Payment(
            payment_id="PMT-E2E-100",
            customer_id=cust.customer_id,
            amount=2500.0,
            payment_method="CREDIT_CARD",
            status="FAILED",
            failure_reason="INSUFFICIENT_FUNDS",
            retry_count=0,
            payment_date=datetime.utcnow()
        )
        db.add(pmt)
        db.commit()

        case_id = "RR-E2E-100"
        case = RecoveryCase(
            case_id=case_id,
            customer_id=cust.customer_id,
            payment_id=pmt.id,
            amount_at_risk=2500.0,
            status="OPEN",
            risk_level="MEDIUM",
            recovery_probability=0.9,
            expected_recovery_value=2250.0,
            created_at=datetime.utcnow()
        )
        db.add(case)
        db.commit()

        # Run execution
        res = client.post(f"/api/recovery/cases/{case_id}/run")
        assert res.status_code == 200
        data = res.json()
        assert data["case_id"] == case_id

        # Verify audit trail logs recorded
        audit_res = client.get(f"/api/recovery/cases/{case_id}/audit")
        assert audit_res.status_code == 200
        logs = audit_res.json()
        assert len(logs) >= 2

    def test_demo_reset_endpoint(self, client: TestClient):
        """Verify demo reset endpoint functionality."""
        res = client.post("/api/demo/reset")
        assert res.status_code in [200, 403]
        if res.status_code == 200:
            assert res.json()["status"] == "SUCCESS"
