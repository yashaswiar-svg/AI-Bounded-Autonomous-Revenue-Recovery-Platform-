"""
Policy Configuration settings for REVIVE AI.
Loads safety boundaries from environment variables with sensible defaults.
"""

import os


class PolicyConfig:
    """Configurable safety thresholds and policy parameters."""

    MAX_PAYMENT_RETRIES: int = int(os.getenv("MAX_PAYMENT_RETRIES", "3"))
    MAX_CONTACT_ATTEMPTS: int = int(os.getenv("MAX_CONTACT_ATTEMPTS", "2"))
    MIN_RETRY_INTERVAL_HOURS: int = int(os.getenv("MIN_RETRY_INTERVAL_HOURS", "24"))
    MAX_WORKFLOW_DAYS: int = int(os.getenv("MAX_WORKFLOW_DAYS", "7"))
    HIGH_VALUE_THRESHOLD: float = float(os.getenv("HIGH_VALUE_THRESHOLD", "20000.0"))

    @classmethod
    def get_summary(cls) -> dict:
        """Return dictionary of current policy configuration."""
        return {
            "max_payment_retries": cls.MAX_PAYMENT_RETRIES,
            "max_contact_attempts": cls.MAX_CONTACT_ATTEMPTS,
            "min_retry_interval_hours": cls.MIN_RETRY_INTERVAL_HOURS,
            "max_workflow_days": cls.MAX_WORKFLOW_DAYS,
            "high_value_threshold": cls.HIGH_VALUE_THRESHOLD,
        }
