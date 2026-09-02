"""
Unit tests for REVIVE AI Agents (Detection, Diagnosis, Recovery, Escalation).
"""

import pytest
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase
from app.agents.detection_agent import DetectionAgent
from app.agents.diagnosis_agent import DiagnosisAgent
from app.agents.recovery_agent import RecoveryAgent, AllowedAction
from app.agents.escalation_agent import EscalationAgent


class TestAgents:
    """Test suite for AI recovery agents."""

    @pytest.fixture
    def mock_data(self):
        customer = Customer(
            customer_id="CUST_AGENT_001",
            name="Agent Customer",
            email="agent@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=12000.0,
            previous_success_rate=0.85,
            opted_out=False,
        )
        payment = Payment(
            payment_id="PAY_AGENT_001",
            customer_id="CUST_AGENT_001",
            amount=2500.0,
            currency="INR",
            payment_method="CARD",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="CARD_EXPIRED",
            retry_count=0,
        )
        case = RecoveryCase(
            case_id="CASE_AGENT_001",
            payment_id=1,
            customer_id="CUST_AGENT_001",
            amount_at_risk=2500.0,
            recovery_probability=0.75,
            expected_recovery_value=1875.0,
            risk_level="MEDIUM",
            status="OPEN",
            attempts=0,
            contact_attempts=0,
            created_at=datetime.utcnow(),
        )
        return case, payment, customer

    def test_detection_agent_eligible_failed_payment(self, mock_data):
        case, payment, customer = mock_data
        det = DetectionAgent.detect_revenue_at_risk(payment, customer)
        assert det["eligible"] is True
        assert det["amount_at_risk"] == 2500.0

    def test_diagnosis_agent_card_expired(self, mock_data):
        case, payment, customer = mock_data
        diag = DiagnosisAgent.diagnose_failure(payment, customer)

        assert diag.failure_reason == "CARD_EXPIRED"
        assert "expired" in diag.diagnosis.lower()
        assert diag.recommended_action == "REQUEST_CARD_UPDATE"
        assert 0.0 <= diag.confidence <= 1.0

    def test_diagnosis_agent_insufficient_funds(self, mock_data):
        case, payment, customer = mock_data
        payment.failure_reason = "INSUFFICIENT_FUNDS"
        diag = DiagnosisAgent.diagnose_failure(payment, customer)

        assert diag.failure_reason == "INSUFFICIENT_FUNDS"
        assert "balance" in diag.diagnosis.lower() or "insufficient" in diag.diagnosis.lower()
        assert diag.recommended_action == "RETRY_PAYMENT"

    def test_recovery_agent_card_expired_recommendation(self, mock_data):
        case, payment, customer = mock_data
        rec = RecoveryAgent.recommend_action(case, payment, customer)

        assert rec.action == AllowedAction.REQUEST_CARD_UPDATE
        assert 0.0 <= rec.confidence <= 1.0
        assert len(rec.reason) > 0

    def test_recovery_agent_network_error_recommendation(self, mock_data):
        case, payment, customer = mock_data
        payment.failure_reason = "NETWORK_ERROR"
        rec = RecoveryAgent.recommend_action(case, payment, customer)

        assert rec.action == AllowedAction.RETRY_PAYMENT

    def test_escalation_agent(self, db: Session, mock_data):
        case, payment, customer = mock_data
        db.add(customer)
        db.commit()

        payment.id = 101
        db.add(payment)
        db.commit()

        case.payment_id = payment.id
        db.add(case)
        db.commit()

        esc_res = EscalationAgent.escalate_case(db, case, reason="Test escalation", escalated_by="Test")
        assert esc_res["current_status"] == "ESCALATED"
        assert case.status == "ESCALATED"
