"""
Unit tests for REVIVE AI Policy Engine and Safety Rules.
"""

import pytest
from datetime import datetime, timedelta

from app.models.customer import Customer
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase
from app.policies.policy_config import PolicyConfig
from app.policies.recovery_policy import RecoveryPolicy


class TestPolicyEngine:
    """Test policy rules and deterministic LLM override safety behavior."""

    @pytest.fixture
    def mock_models(self):
        customer = Customer(
            customer_id="CUST_POL_001",
            name="Policy Customer",
            email="policy@example.com",
            customer_type="INDIVIDUAL",
            lifetime_value=10000.0,
            previous_success_rate=0.8,
            opted_out=False,
        )
        payment = Payment(
            payment_id="PAY_POL_001",
            customer_id="CUST_POL_001",
            amount=1500.0,
            currency="INR",
            payment_method="UPI",
            payment_date=datetime.utcnow(),
            status="FAILED",
            failure_reason="INSUFFICIENT_FUNDS",
            retry_count=0,
        )
        case = RecoveryCase(
            case_id="CASE_POL_001",
            payment_id=1,
            customer_id="CUST_POL_001",
            amount_at_risk=1500.0,
            recovery_probability=0.85,
            expected_recovery_value=1275.0,
            risk_level="MEDIUM",
            status="OPEN",
            attempts=0,
            contact_attempts=0,
            created_at=datetime.utcnow(),
        )
        return case, payment, customer

    def test_rule1_payment_success_stops(self, mock_models):
        case, payment, customer = mock_models
        payment.status = "SUCCESS"

        res = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "RETRY_PAYMENT")
        assert res["allowed"] is False
        assert res["action"] == "STOP"
        assert res["overridden"] is True

        res_stop = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "STOP")
        assert res_stop["allowed"] is True
        assert res_stop["action"] == "STOP"

    def test_rule2_customer_opted_out(self, mock_models):
        case, payment, customer = mock_models
        customer.opted_out = True

        res = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "SEND_EMAIL")
        assert res["allowed"] is False
        assert res["action"] == "STOP"
        assert res["overridden"] is True

    def test_rule3_max_retries_exceeded_override(self, mock_models):
        case, payment, customer = mock_models
        payment.retry_count = PolicyConfig.MAX_PAYMENT_RETRIES

        # LLM recommends RETRY_PAYMENT, but policy must reject & override with ESCALATE_HUMAN
        res = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "RETRY_PAYMENT")
        assert res["allowed"] is False
        assert res["action"] == "ESCALATE_HUMAN"
        assert res["overridden"] is True
        assert "Maximum retry limit" in res["reason"]

    def test_rule4_max_contact_attempts_exceeded(self, mock_models):
        case, payment, customer = mock_models
        case.contact_attempts = PolicyConfig.MAX_CONTACT_ATTEMPTS

        res = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "SEND_WHATSAPP")
        assert res["allowed"] is False
        assert res["action"] == "ESCALATE_HUMAN"
        assert res["overridden"] is True

    def test_rule5_high_value_requires_human_review(self, mock_models):
        case, payment, customer = mock_models
        case.amount_at_risk = PolicyConfig.HIGH_VALUE_THRESHOLD + 5000.0

        res = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "RETRY_PAYMENT")
        assert res["allowed"] is False
        assert res["action"] == "ESCALATE_HUMAN"
        assert res["overridden"] is True

    def test_rule6_workflow_expiration(self, mock_models):
        case, payment, customer = mock_models
        case.created_at = datetime.utcnow() - timedelta(days=PolicyConfig.MAX_WORKFLOW_DAYS + 1)

        res = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "SEND_EMAIL")
        assert res["allowed"] is False
        assert res["action"] == "ESCALATE_HUMAN"
        assert res["overridden"] is True

    def test_rule7_customer_requested_human(self, mock_models):
        case, payment, customer = mock_models
        res = RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "RETRY_PAYMENT", customer_requested_human=True)
        assert res["allowed"] is False
        assert res["action"] == "ESCALATE_HUMAN"
        assert res["overridden"] is True
