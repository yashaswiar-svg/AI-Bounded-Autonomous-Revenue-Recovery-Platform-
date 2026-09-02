"""
End-to-End Orchestrator, Policy Override, Idempotency, and API tests for REVIVE AI Phase 3.
"""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase
from app.agents.agent_orchestrator import AgentOrchestrator
from app.policies.policy_config import PolicyConfig
from app.policies.recovery_policy import RecoveryPolicy


class TestOrchestratorAndWorkflows:
    """End-to-End integration test suite."""

    def test_demo_scenario_1_successful_recovery(self, db: Session):
        """
        DEMO 1: Customer payment fails (INSUFFICIENT_FUNDS, ₹999), retry count 0.
        Workflow runs: DETECTED -> DIAGNOSED -> DECISION_MADE -> POLICY_APPROVED -> RETRY -> SUCCESS -> RECOVERED.
        """
        customer = Customer(
            customer_id="CUST_DEMO_1",
            name="Demo Customer 1",
            email="demo1@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=5000.0,
            previous_success_rate=0.90,
            total_payments=5,
            successful_payments=4,
            opted_out=False,
        )
        db.add(customer)

        payment = Payment(
            payment_id="PAY_DEMO_1",
            customer_id="CUST_DEMO_1",
            amount=999.0,
            currency="INR",
            payment_method="UPI",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="INSUFFICIENT_FUNDS",
            retry_count=0,
            days_overdue=1,
        )
        db.add(payment)
        db.commit()

        case = RecoveryCase(
            case_id="CASE_DEMO_1",
            payment_id=payment.id,
            customer_id="CUST_DEMO_1",
            amount_at_risk=999.0,
            recovery_probability=0.90,
            expected_recovery_value=899.10,
            risk_level="LOW",
            status="OPEN",
            created_at=datetime.utcnow(),
        )
        db.add(case)
        db.commit()

        # Execute workflow with seed=1 (guarantees simulated retry success)
        res = AgentOrchestrator.run_recovery_case(db, case_id="CASE_DEMO_1", seed=1)

        db.refresh(payment)
        db.refresh(case)

        assert res["final_status"] == "RECOVERED"
        assert res["amount_recovered"] == 999.0
        assert payment.status == "SUCCESS"
        assert case.status == "RECOVERED"
        assert payment.retry_count == 1

    def test_demo_scenario_2_policy_override_bounded_autonomy(self, db: Session):
        """
        DEMO 2: Mandatory Policy Override Test.
        Payment retry count = 3 (Max retries reached).
        Agent recommends RETRY_PAYMENT, but Policy Engine REJECTS and overrides to ESCALATE_HUMAN.
        """
        customer = Customer(
            customer_id="CUST_DEMO_2",
            name="Demo Customer 2",
            email="demo2@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=3000.0,
            previous_success_rate=0.70,
            opted_out=False,
        )
        db.add(customer)

        payment = Payment(
            payment_id="PAY_DEMO_2",
            customer_id="CUST_DEMO_2",
            amount=999.0,
            currency="INR",
            payment_method="CARD",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="INSUFFICIENT_FUNDS",
            retry_count=PolicyConfig.MAX_PAYMENT_RETRIES,  # 3 retries
            days_overdue=5,
        )
        db.add(payment)
        db.commit()

        case = RecoveryCase(
            case_id="CASE_DEMO_2",
            payment_id=payment.id,
            customer_id="CUST_DEMO_2",
            amount_at_risk=999.0,
            recovery_probability=0.60,
            expected_recovery_value=599.40,
            risk_level="MEDIUM",
            status="OPEN",
            created_at=datetime.utcnow(),
        )
        db.add(case)
        db.commit()

        # Test Policy Engine directly rejecting proposed RETRY_PAYMENT when retry_count = 3
        pol_check = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, proposed_action="RETRY_PAYMENT")
        assert pol_check["allowed"] is False
        assert pol_check["action"] == "ESCALATE_HUMAN"
        assert pol_check["overridden"] is True

        # Run single step
        res = AgentOrchestrator.run_single_step(db, case_id="CASE_DEMO_2")
        db.refresh(case)

        assert res["status"] == "ESCALATED"
        assert res["action_taken"] == "ESCALATE_HUMAN"
        assert case.status == "ESCALATED"

    def test_idempotency_prevent_duplicate_execution(self, db: Session):
        """
        Test that running a RECOVERED case again returns 'already recovered' without executing.
        """
        customer = Customer(
            customer_id="CUST_IDEMP",
            name="Idempotent Customer",
            email="idemp@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=1000.0,
            previous_success_rate=1.0,
            opted_out=False,
        )
        db.add(customer)

        payment = Payment(
            payment_id="PAY_IDEMP",
            customer_id="CUST_IDEMP",
            amount=500.0,
            currency="INR",
            payment_method="UPI",
            payment_date=datetime.utcnow(),
            status="SUCCESS",
            failure_reason="NONE",
            retry_count=1,
        )
        db.add(payment)
        db.commit()

        case = RecoveryCase(
            case_id="CASE_IDEMP",
            payment_id=payment.id,
            customer_id="CUST_IDEMP",
            amount_at_risk=500.0,
            recovery_probability=0.95,
            expected_recovery_value=475.0,
            risk_level="LOW",
            status="RECOVERED",
            created_at=datetime.utcnow(),
        )
        db.add(case)
        db.commit()

        res = AgentOrchestrator.run_recovery_case(db, case_id="CASE_IDEMP")
        assert res["final_status"] == "RECOVERED"
        assert res["action_taken"] == "NONE"
        assert "already" in res["message"].lower()

    def test_api_agent_status(self, client: TestClient):
        response = client.get("/api/agent/status")
        assert response.status_code == 200
        data = response.json()
        assert data["agent"] == "REVIVE Recovery Agent"
        assert data["ai_mode"] in ["LLM", "FALLBACK"]
        assert data["policy_engine"] == "ACTIVE"
        assert data["max_retry_attempts"] == 3

    def test_api_case_run_and_audit_timeline(self, client: TestClient, db: Session):
        customer = Customer(
            customer_id="CUST_API_RUN",
            name="API Run Customer",
            email="apirun@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=8000.0,
            previous_success_rate=0.85,
            opted_out=False,
        )
        db.add(customer)

        payment = Payment(
            payment_id="PAY_API_RUN",
            customer_id="CUST_API_RUN",
            amount=1200.0,
            currency="INR",
            payment_method="CARD",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="NETWORK_ERROR",
            retry_count=0,
        )
        db.add(payment)
        db.commit()

        case = RecoveryCase(
            case_id="CASE_API_RUN",
            payment_id=payment.id,
            customer_id="CUST_API_RUN",
            amount_at_risk=1200.0,
            recovery_probability=0.85,
            expected_recovery_value=1020.0,
            risk_level="LOW",
            status="OPEN",
            created_at=datetime.utcnow(),
        )
        db.add(case)
        db.commit()

        # 1. Run case via API
        resp_run = client.post("/api/recovery/cases/CASE_API_RUN/run")
        assert resp_run.status_code == 200
        data_run = resp_run.json()
        assert data_run["case_id"] == "CASE_API_RUN"

        # 2. Get Audit history
        resp_audit = client.get("/api/recovery/cases/CASE_API_RUN/audit")
        assert resp_audit.status_code == 200
        data_audit = resp_audit.json()
        assert len(data_audit) > 0

        # 3. Get Timeline
        resp_timeline = client.get("/api/recovery/cases/CASE_API_RUN/timeline")
        assert resp_timeline.status_code == 200
        data_timeline = resp_timeline.json()
        assert len(data_timeline) > 0

    def test_api_batch_recovery_and_metrics(self, client: TestClient, db: Session):
        # Trigger batch run
        resp_batch = client.post("/api/recovery/run-batch", json={"limit": 50})
        assert resp_batch.status_code == 200
        data_batch = resp_batch.json()

        assert "cases_processed" in data_batch
        assert "recovered_revenue" in data_batch

        # Fetch metrics
        resp_metrics = client.get("/api/recovery/metrics")
        assert resp_metrics.status_code == 200
        data_metrics = resp_metrics.json()

        assert "actual_recovered_revenue" in data_metrics
        assert "recovery_rate" in data_metrics
