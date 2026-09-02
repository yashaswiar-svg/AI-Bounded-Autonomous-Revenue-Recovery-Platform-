"""
Deterministic Policy Engine for REVIVE AI.
Evaluates proposed recovery actions against safety boundaries.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional

from app.models.recovery_case import RecoveryCase
from app.models.payment import Payment
from app.models.customer import Customer
from app.policies.policy_config import PolicyConfig


class PolicyEngine:
    """
    Evaluates proposed actions against deterministic business policies.
    Guarantees that LLM recommendations never bypass security or safety rules.
    """

    COMMUNICATION_ACTIONS = {"SEND_EMAIL", "SEND_WHATSAPP", "SEND_SMS"}

    @staticmethod
    def evaluate_proposed_action(
        case: RecoveryCase,
        payment: Payment,
        customer: Customer,
        proposed_action: str,
        customer_requested_human: bool = False
    ) -> Dict[str, Any]:
        """
        Evaluate if a proposed recovery action is permitted by policy rules.

        Args:
            case: RecoveryCase instance
            payment: Payment instance
            customer: Customer instance
            proposed_action: Proposed action name (e.g. RETRY_PAYMENT, SEND_WHATSAPP)
            customer_requested_human: True if customer explicitly requested human support

        Returns:
            Dictionary containing:
                - allowed (bool): True if allowed
                - action (str): Final approved action (may be overridden)
                - reason (str): Explanation of policy decision
                - overridden (bool): True if LLM recommendation was rejected/modified
                - alternative_action (str, optional): Suggested fallback action if rejected
        """
        # RULE 1 — PAYMENT SUCCESS
        if payment.status == "SUCCESS":
            if proposed_action == "STOP":
                return {
                    "allowed": True,
                    "action": "STOP",
                    "reason": "Payment has already succeeded. Workflow stopped.",
                    "overridden": False,
                }
            return {
                "allowed": False,
                "action": "STOP",
                "reason": "Payment is already marked as SUCCESS. Further recovery prohibited.",
                "overridden": True,
                "alternative_action": "STOP",
            }

        # RULE 2 — CUSTOMER OPT-OUT
        if customer.opted_out:
            if proposed_action == "STOP":
                return {
                    "allowed": True,
                    "action": "STOP",
                    "reason": "Customer opted out of communications. Workflow stopped.",
                    "overridden": False,
                }
            return {
                "allowed": False,
                "action": "STOP",
                "reason": "Customer has opted out. Automated recovery actions forbidden.",
                "overridden": True,
                "alternative_action": "STOP",
            }

        # RULE 7 — CUSTOMER REQUESTS HUMAN
        if customer_requested_human:
            if proposed_action == "ESCALATE_HUMAN":
                return {
                    "allowed": True,
                    "action": "ESCALATE_HUMAN",
                    "reason": "Customer explicitly requested human assistance.",
                    "overridden": False,
                }
            return {
                "allowed": False,
                "action": "ESCALATE_HUMAN",
                "reason": "Customer requested human support. Overriding to human escalation.",
                "overridden": True,
                "alternative_action": "ESCALATE_HUMAN",
            }

        # RULE 6 — WORKFLOW EXPIRATION
        now = datetime.utcnow()
        case_created = case.created_at or now
        workflow_age_days = (now - case_created).days
        if workflow_age_days >= PolicyConfig.MAX_WORKFLOW_DAYS:
            if proposed_action == "ESCALATE_HUMAN":
                return {
                    "allowed": True,
                    "action": "ESCALATE_HUMAN",
                    "reason": f"Workflow duration ({workflow_age_days} days) reached max limit ({PolicyConfig.MAX_WORKFLOW_DAYS} days).",
                    "overridden": False,
                }
            return {
                "allowed": False,
                "action": "ESCALATE_HUMAN",
                "reason": f"Workflow expired ({workflow_age_days} days old >= max {PolicyConfig.MAX_WORKFLOW_DAYS} days). Mandatory human escalation.",
                "overridden": True,
                "alternative_action": "ESCALATE_HUMAN",
            }

        # RULE 3 — MAX PAYMENT RETRIES
        if proposed_action == "RETRY_PAYMENT":
            if payment.retry_count >= PolicyConfig.MAX_PAYMENT_RETRIES:
                return {
                    "allowed": False,
                    "action": "ESCALATE_HUMAN",
                    "reason": f"Maximum retry limit ({payment.retry_count}/{PolicyConfig.MAX_PAYMENT_RETRIES}) reached.",
                    "overridden": True,
                    "alternative_action": "ESCALATE_HUMAN",
                }

        # RULE 4 — MAX CONTACT ATTEMPTS
        if proposed_action in PolicyEngine.COMMUNICATION_ACTIONS:
            contact_count = case.contact_attempts or 0
            if contact_count >= PolicyConfig.MAX_CONTACT_ATTEMPTS:
                return {
                    "allowed": False,
                    "action": "ESCALATE_HUMAN",
                    "reason": f"Maximum customer contact attempts ({contact_count}/{PolicyConfig.MAX_CONTACT_ATTEMPTS}) reached.",
                    "overridden": True,
                    "alternative_action": "ESCALATE_HUMAN",
                }

        # RULE 5 — HIGH VALUE CASE
        if case.amount_at_risk >= PolicyConfig.HIGH_VALUE_THRESHOLD:
            # Sensitive automated actions on high-value cases require human review
            if proposed_action in {"RETRY_PAYMENT", "REQUEST_CARD_UPDATE"}:
                return {
                    "allowed": False,
                    "action": "ESCALATE_HUMAN",
                    "reason": f"High value amount (₹{case.amount_at_risk:,.2f} >= threshold ₹{PolicyConfig.HIGH_VALUE_THRESHOLD:,.2f}) requires human review prior to automated execution.",
                    "overridden": True,
                    "alternative_action": "ESCALATE_HUMAN",
                }

        # If all checks pass
        return {
            "allowed": True,
            "action": proposed_action,
            "reason": f"Proposed action '{proposed_action}' approved by policy engine.",
            "overridden": False,
        }


# Alias for convenience
RecoveryPolicy = PolicyEngine
