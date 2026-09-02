"""
Payment Retry Simulator for REVIVE AI.
Simulates payment retry outcomes based on ML recovery probability and payment context.
Does NOT execute real financial transactions.
"""

import random
from typing import Dict, Any, Optional
from app.models.payment import Payment


class PaymentSimulator:
    """
    Simulates payment processing retries.
    Uses ML recovery probability, failure reason, and retry history to determine outcome.
    """

    @staticmethod
    def simulate_retry(
        payment: Payment,
        recovery_probability: float = 0.5,
        seed: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Simulate a payment retry attempt.

        Args:
            payment: Payment instance
            recovery_probability: ML estimated recovery probability (0.0 to 1.0)
            seed: Optional random seed for reproducible testing

        Returns:
            Dictionary with result status ('SUCCESS' or 'FAILED') and details
        """
        if seed is not None:
            random.seed(seed)

        # Base success probability from ML model
        effective_prob = recovery_probability

        # Adjust for failure reason characteristics
        reason_adjustments = {
            "NETWORK_ERROR": 0.15,          # High chance of working on retry
            "CHECKOUT_ABANDONMENT": 0.10,    # Customer retry likely
            "INSUFFICIENT_FUNDS": 0.05,     # Balance may have been topped up
            "MANDATE_FAILURE": 0.0,
            "CARD_EXPIRED": -0.20,           # Unlikely to succeed without card update
            "BANK_DECLINED": -0.15,          # Persistent issue unless resolved
            "OTHER": -0.05,
        }

        adj = reason_adjustments.get(payment.failure_reason, 0.0)
        effective_prob += adj

        # Adjust for retry count (success probability decays slightly on repeated retries)
        effective_prob = effective_prob * (0.90 ** payment.retry_count)

        # Clip probability to [0.05, 0.95]
        effective_prob = max(0.05, min(0.95, effective_prob))

        # Roll die
        roll = random.random()
        is_success = roll < effective_prob

        if is_success:
            return {
                "status": "SUCCESS",
                "simulated_at": "SYSTEM",
                "message": f"Payment retry succeeded on attempt #{payment.retry_count + 1}.",
                "probability_used": round(effective_prob, 4),
            }
        else:
            return {
                "status": "FAILED",
                "simulated_at": "SYSTEM",
                "message": f"Payment retry failed on attempt #{payment.retry_count + 1} ({payment.failure_reason}).",
                "probability_used": round(effective_prob, 4),
            }
