"""
Detection Agent for REVIVE AI.
Identifies failed payments eligible for recovery.
"""

from typing import Dict, Any
from app.models.payment import Payment
from app.models.customer import Customer
from app.models.recovery_case import RecoveryCase


class DetectionAgent:
    """Detects failed payment opportunities in the system."""

    @staticmethod
    def detect_revenue_at_risk(
        payment: Payment,
        customer: Customer
    ) -> Dict[str, Any]:
        """
        Evaluate if a payment represents valid revenue at risk.

        Args:
            payment: Payment instance
            customer: Customer instance

        Returns:
            Dictionary with detection status and risk evaluation
        """
        if payment.status != "FAILED":
            return {
                "eligible": False,
                "reason": f"Payment status is '{payment.status}', not FAILED.",
                "amount_at_risk": 0.0,
            }

        if customer.opted_out:
            return {
                "eligible": False,
                "reason": "Customer has opted out of recovery communications.",
                "amount_at_risk": payment.amount,
            }

        return {
            "eligible": True,
            "reason": f"Failed payment detected ({payment.failure_reason}). Revenue at risk: ₹{payment.amount:,.2f}.",
            "amount_at_risk": payment.amount,
            "customer_id": customer.customer_id,
            "payment_id": payment.payment_id,
        }
