"""
Recovery Decision Agent for REVIVE AI.
Evaluates case context to recommend the next bounded recovery intervention.
Supports LLM proposals and deterministic fallback rules.
"""

import json
from enum import Enum
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator

from app.models.recovery_case import RecoveryCase
from app.models.payment import Payment
from app.models.customer import Customer
from app.policies.policy_config import PolicyConfig
from app.services.llm_service import LLMService
from app.agents.prompts import RECOVERY_DECISION_SYSTEM_PROMPT


class AllowedAction(str, Enum):
    """Strictly bounded enum of permissible recovery actions."""

    RETRY_PAYMENT = "RETRY_PAYMENT"
    SEND_EMAIL = "SEND_EMAIL"
    SEND_WHATSAPP = "SEND_WHATSAPP"
    SEND_SMS = "SEND_SMS"
    REQUEST_CARD_UPDATE = "REQUEST_CARD_UPDATE"
    CREATE_PROMISE_TO_PAY = "CREATE_PROMISE_TO_PAY"
    ESCALATE_HUMAN = "ESCALATE_HUMAN"
    STOP = "STOP"


class RecoveryDecision(BaseModel):
    """Structured recovery recommendation output schema."""

    action: AllowedAction
    reason: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    expected_outcome: str

    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        return max(0.0, min(1.0, float(v)))


class RecoveryAgent:
    """Recommends next recovery action for a recovery case."""

    @classmethod
    def recommend_action(
        cls,
        case: RecoveryCase,
        payment: Payment,
        customer: Customer
    ) -> RecoveryDecision:
        """
        Generate recovery recommendation.

        Args:
            case: RecoveryCase instance
            payment: Payment instance
            customer: Customer instance

        Returns:
            RecoveryDecision object
        """
        # Try LLM if available
        if LLMService.is_available():
            user_prompt = (
                f"Case ID: {case.case_id}\n"
                f"Payment Amount: ₹{payment.amount:,.2f}\n"
                f"Failure Reason: {payment.failure_reason}\n"
                f"Retry Count: {payment.retry_count}\n"
                f"Contact Attempts: {case.contact_attempts}\n"
                f"Recovery Probability: {case.recovery_probability:.2f}\n"
                f"Expected Recovery Value: ₹{case.expected_recovery_value:,.2f}\n"
                f"Risk Level: {case.risk_level}\n"
                f"Customer Previous Success Rate: {customer.previous_success_rate*100:.1f}%\n"
                f"Customer Opted Out: {customer.opted_out}\n"
            )

            raw_resp, mode = LLMService.generate_completion(
                RECOVERY_DECISION_SYSTEM_PROMPT,
                user_prompt,
                temperature=0.2
            )

            if raw_resp:
                try:
                    data = json.loads(raw_resp)
                    action_str = data.get("action", "").upper()
                    if action_str in AllowedAction.__members__:
                        return RecoveryDecision(
                            action=AllowedAction[action_str],
                            reason=data.get("reason", "LLM recommended recovery action."),
                            confidence=float(data.get("confidence", 0.85)),
                            expected_outcome=data.get("expected_outcome", "Optimal recovery progress."),
                        )
                except Exception as e:
                    print(f"⚠️  LLM Recovery recommendation parsing error ({e}), using rule engine.")

        # Fallback deterministic business rules
        if payment.status == "SUCCESS":
            return RecoveryDecision(
                action=AllowedAction.STOP,
                reason="Payment is already successful.",
                confidence=1.0,
                expected_outcome="Workflow completed.",
            )

        if customer.opted_out:
            return RecoveryDecision(
                action=AllowedAction.STOP,
                reason="Customer has opted out of communication.",
                confidence=1.0,
                expected_outcome="Workflow stopped.",
            )

        if payment.retry_count >= PolicyConfig.MAX_PAYMENT_RETRIES:
            return RecoveryDecision(
                action=AllowedAction.ESCALATE_HUMAN,
                reason=f"Payment retry limit ({payment.retry_count}/{PolicyConfig.MAX_PAYMENT_RETRIES}) reached.",
                confidence=0.95,
                expected_outcome="Human agent intervention required.",
            )

        if (case.contact_attempts or 0) >= PolicyConfig.MAX_CONTACT_ATTEMPTS:
            return RecoveryDecision(
                action=AllowedAction.ESCALATE_HUMAN,
                reason=f"Customer contact limit ({case.contact_attempts}/{PolicyConfig.MAX_CONTACT_ATTEMPTS}) reached.",
                confidence=0.95,
                expected_outcome="Human agent outreach required.",
            )

        # Rule-based mapping by failure reason
        reason = payment.failure_reason
        if reason == "INSUFFICIENT_FUNDS":
            if payment.retry_count == 0:
                return RecoveryDecision(
                    action=AllowedAction.RETRY_PAYMENT,
                    reason="High probability of success on initial retry after balance refresh.",
                    confidence=0.88,
                    expected_outcome="Simulated payment success.",
                )
            else:
                return RecoveryDecision(
                    action=AllowedAction.SEND_WHATSAPP,
                    reason="Initial retry failed; sending subtle WhatsApp reminder to customer.",
                    confidence=0.82,
                    expected_outcome="Customer tops up account balance.",
                )

        elif reason == "CARD_EXPIRED":
            return RecoveryDecision(
                action=AllowedAction.REQUEST_CARD_UPDATE,
                reason="Stored payment method expired; prompt customer for new card details.",
                confidence=0.92,
                expected_outcome="Customer updates credit card in portal.",
            )

        elif reason == "NETWORK_ERROR":
            return RecoveryDecision(
                action=AllowedAction.RETRY_PAYMENT,
                reason="Temporary network error; immediate retry is recommended.",
                confidence=0.90,
                expected_outcome="Successful gateway processing.",
            )

        elif reason == "CHECKOUT_ABANDONMENT":
            return RecoveryDecision(
                action=AllowedAction.SEND_EMAIL,
                reason="Checkout abandoned; email reminder sent to assist checkout completion.",
                confidence=0.85,
                expected_outcome="Customer completes checkout.",
            )

        elif reason == "BANK_DECLINED":
            return RecoveryDecision(
                action=AllowedAction.SEND_WHATSAPP,
                reason="Bank declined authorization; notify customer to contact issuing bank.",
                confidence=0.80,
                expected_outcome="Customer resolves block with bank.",
            )

        elif reason == "MANDATE_FAILURE":
            return RecoveryDecision(
                action=AllowedAction.REQUEST_CARD_UPDATE,
                reason="Mandate authentication failed; request updated payment method.",
                confidence=0.85,
                expected_outcome="Customer re-authenticates payment mandate.",
            )

        # Default action
        return RecoveryDecision(
            action=AllowedAction.SEND_EMAIL,
            reason="General payment failure outreach.",
            confidence=0.75,
            expected_outcome="Customer contacts support.",
        )
