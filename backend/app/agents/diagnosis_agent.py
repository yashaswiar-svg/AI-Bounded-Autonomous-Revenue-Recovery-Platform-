"""
Failure Diagnosis Agent for REVIVE AI.
Analyzes payment failure reasons and customer context to produce structured diagnoses.
Supports LLM generation and deterministic fallback logic.
"""

import json
from typing import Dict, Any
from pydantic import BaseModel, Field, field_validator

from app.models.payment import Payment
from app.models.customer import Customer
from app.services.llm_service import LLMService
from app.agents.prompts import DIAGNOSIS_SYSTEM_PROMPT


class DiagnosisResult(BaseModel):
    """Structured failure diagnosis output schema."""

    failure_reason: str
    diagnosis: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    recommended_action: str
    explanation: str

    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        return max(0.0, min(1.0, float(v)))


class DiagnosisAgent:
    """Diagnoses payment failure reasons with structured outputs."""

    FALLBACK_DIAGNOSES = {
        "INSUFFICIENT_FUNDS": {
            "diagnosis": "The payment failed because the available account balance was insufficient.",
            "recommended_action": "RETRY_PAYMENT",
            "explanation": "Account balance may be replenished; retrying after delay is appropriate.",
            "confidence": 0.90,
        },
        "CARD_EXPIRED": {
            "diagnosis": "The stored payment method appears to be expired or invalid.",
            "recommended_action": "REQUEST_CARD_UPDATE",
            "explanation": "Expired card requires customer update before retry can succeed.",
            "confidence": 0.95,
        },
        "NETWORK_ERROR": {
            "diagnosis": "The payment failed due to a temporary network or gateway communication error.",
            "recommended_action": "RETRY_PAYMENT",
            "explanation": "Transient connection issues typically resolve upon standard retry.",
            "confidence": 0.85,
        },
        "BANK_DECLINED": {
            "diagnosis": "The issuing bank declined the transaction authorization.",
            "recommended_action": "SEND_WHATSAPP",
            "explanation": "Direct customer communication advised to prompt cardholder to contact bank.",
            "confidence": 0.80,
        },
        "MANDATE_FAILURE": {
            "diagnosis": "The recurring payment mandate authorization was unsuccessful.",
            "recommended_action": "REQUEST_CARD_UPDATE",
            "explanation": "Mandate requires re-authorization or payment method update.",
            "confidence": 0.85,
        },
        "CHECKOUT_ABANDONMENT": {
            "diagnosis": "The customer initiated checkout but did not complete final authorization.",
            "recommended_action": "SEND_EMAIL",
            "explanation": "Friendly email reminder encourages completion of abandoned checkout.",
            "confidence": 0.90,
        },
        "OTHER": {
            "diagnosis": "Payment processing failed due to an unspecified gateway error.",
            "recommended_action": "SEND_EMAIL",
            "explanation": "Customer outreach recommended to investigate payment issue.",
            "confidence": 0.70,
        },
    }

    @classmethod
    def diagnose_failure(
        cls,
        payment: Payment,
        customer: Customer
    ) -> DiagnosisResult:
        """
        Produce failure diagnosis for payment.

        Args:
            payment: Payment instance
            customer: Customer instance

        Returns:
            DiagnosisResult object
        """
        # Try LLM if available
        if LLMService.is_available():
            user_prompt = (
                f"Payment ID: {payment.payment_id}\n"
                f"Amount: ₹{payment.amount:,.2f} {payment.currency}\n"
                f"Payment Method: {payment.payment_method}\n"
                f"Failure Reason: {payment.failure_reason}\n"
                f"Retry Count: {payment.retry_count}\n"
                f"Days Overdue: {payment.days_overdue}\n"
                f"Customer Type: {customer.customer_type}\n"
                f"Historical Success Rate: {customer.previous_success_rate*100:.1f}%\n"
            )

            raw_resp, mode = LLMService.generate_completion(
                DIAGNOSIS_SYSTEM_PROMPT,
                user_prompt,
                temperature=0.2
            )

            if raw_resp:
                try:
                    data = json.loads(raw_resp)
                    return DiagnosisResult(
                        failure_reason=payment.failure_reason,
                        diagnosis=data.get("diagnosis", "Payment processing failed."),
                        confidence=float(data.get("confidence", 0.85)),
                        recommended_action=data.get("recommended_action", "RETRY_PAYMENT"),
                        explanation=data.get("explanation", "LLM diagnostic evaluation."),
                    )
                except Exception as e:
                    print(f"⚠️  LLM Diagnosis parsing error ({e}), falling back to rule engine.")

        # Fallback deterministic diagnosis
        fallback = cls.FALLBACK_DIAGNOSES.get(
            payment.failure_reason,
            cls.FALLBACK_DIAGNOSES["OTHER"]
        )

        return DiagnosisResult(
            failure_reason=payment.failure_reason,
            diagnosis=fallback["diagnosis"],
            confidence=fallback["confidence"],
            recommended_action=fallback["recommended_action"],
            explanation=fallback["explanation"],
        )
