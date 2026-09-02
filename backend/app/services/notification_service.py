"""
Notification Simulator Service for REVIVE AI.
Simulates sending customer communications (Email, WhatsApp, SMS) using safe templates.
Does NOT send real messages or expose sensitive customer financial credentials.
"""

import uuid
from datetime import datetime
from typing import Dict, Any
from app.models.customer import Customer
from app.models.payment import Payment


class NotificationService:
    """
    Simulates multi-channel customer communications.
    """

    SAFE_TEMPLATES = {
        "SEND_EMAIL": (
            "Subject: Payment Update Required for Your Recent Order\n\n"
            "Hello {customer_name},\n\n"
            "We were unable to complete your payment of ₹{amount:,.2f} for your order.\n"
            "Please log in to your account or visit the merchant payment portal to update your payment method.\n\n"
            "If you need assistance, please reply to this email or contact support.\n\n"
            "Best regards,\nCustomer Support Team"
        ),
        "SEND_WHATSAPP": (
            "Hi {customer_name}, your recent payment of ₹{amount:,.2f} could not be processed. "
            "Please update your payment method using the secure link provided in your account dashboard. "
            "Reply HELP if you need support."
        ),
        "SEND_SMS": (
            "REVIVE Notice: Payment of ₹{amount:,.2f} failed. "
            "Please update your payment details at your account dashboard. Support: help@merchant.com"
        ),
        "REQUEST_CARD_UPDATE": (
            "Hello {customer_name},\n\n"
            "Your payment method on file for ₹{amount:,.2f} appears to be expired or invalid. "
            "Please update your card details securely in your account settings to continue your subscription."
        ),
    }

    @classmethod
    def simulate_send_notification(
        cls,
        action_type: str,
        customer: Customer,
        payment: Payment
    ) -> Dict[str, Any]:
        """
        Simulate message delivery over specified channel.

        Args:
            action_type: Action type (SEND_EMAIL, SEND_WHATSAPP, SEND_SMS, REQUEST_CARD_UPDATE)
            customer: Customer instance
            payment: Payment instance

        Returns:
            Dictionary with delivery status, message ID, and safe message content
        """
        msg_id = f"MSG-{uuid.uuid4().hex[:8].upper()}"

        template = cls.SAFE_TEMPLATES.get(
            action_type,
            "Hello {customer_name}, please update your payment of ₹{amount:,.2f}."
        )

        formatted_content = template.format(
            customer_name=customer.name,
            amount=payment.amount
        )

        channel_map = {
            "SEND_EMAIL": "EMAIL",
            "SEND_WHATSAPP": "WHATSAPP",
            "SEND_SMS": "SMS",
            "REQUEST_CARD_UPDATE": "EMAIL_PORTAL",
        }

        channel = channel_map.get(action_type, "SYSTEM")

        return {
            "status": "SIMULATED",
            "message_id": msg_id,
            "channel": channel,
            "recipient_email": customer.email,
            "recipient_phone": customer.phone or "N/A",
            "action_type": action_type,
            "content": formatted_content,
            "timestamp": datetime.utcnow().isoformat(),
        }
