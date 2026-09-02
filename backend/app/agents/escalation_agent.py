"""
Human Escalation Agent for REVIVE AI.
Handles creation and logging of human escalations when policy limits are reached
or complex cases require manual agent review.
"""

from datetime import datetime
from typing import Dict, Any
from sqlalchemy.orm import Session

from app.models.recovery_case import RecoveryCase
from app.models.payment import Payment
from app.services.audit_service import AuditService


class EscalationAgent:
    """Manages escalation of recovery cases to human operators."""

    @classmethod
    def escalate_case(
        cls,
        db: Session,
        case: RecoveryCase,
        reason: str,
        escalated_by: str = "PolicyEngine"
    ) -> Dict[str, Any]:
        """
        Mark recovery case as ESCALATED and record audit log.

        Args:
            db: Database session
            case: RecoveryCase instance
            reason: Reason for escalation
            escalated_by: Agent or service triggering escalation

        Returns:
            Dictionary with escalation summary
        """
        previous_status = case.status
        case.status = "ESCALATED"
        case.resolved_at = None

        # Log audit event
        AuditService.log_event(
            db=db,
            case_id=case.case_id,
            event="CASE_ESCALATED",
            decision="ESCALATE_HUMAN",
            agent_name=escalated_by,
            reason=reason,
        )

        db.commit()
        db.refresh(case)

        return {
            "case_id": case.case_id,
            "previous_status": previous_status,
            "current_status": "ESCALATED",
            "reason": reason,
            "escalated_by": escalated_by,
            "timestamp": datetime.utcnow().isoformat(),
        }
