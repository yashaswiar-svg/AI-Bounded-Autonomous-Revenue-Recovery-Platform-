"""
Audit & Timeline Service for REVIVE AI.
Manages creation of AuditLog records and construction of human-readable timelines.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.recovery_case import RecoveryCase
from app.models.recovery_action import RecoveryAction


class AuditService:
    """Handles audit trail logging and timeline construction."""

    @staticmethod
    def log_event(
        db: Session,
        case_id: str,
        event: str,
        decision: str,
        agent_name: Optional[str] = None,
        reason: Optional[str] = None
    ) -> AuditLog:
        """
        Record a new audit log entry.

        Args:
            db: Database session
            case_id: Case ID string
            event: Event description
            decision: Decision outcome
            agent_name: Name of agent/service creating entry
            reason: Optional explanation

        Returns:
            Created AuditLog instance
        """
        log_entry = AuditLog(
            case_id=case_id,
            agent_name=agent_name or "System",
            event=event,
            decision=decision,
            reason=reason,
            timestamp=datetime.utcnow(),
        )
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)
        return log_entry

    @staticmethod
    def get_case_audit_logs(db: Session, case_id: str) -> List[Dict[str, Any]]:
        """
        Get complete audit logs for a case, sorted by timestamp ascending.

        Args:
            db: Database session
            case_id: Case ID string

        Returns:
            List of audit log dictionaries
        """
        logs = db.query(AuditLog).filter(
            AuditLog.case_id == case_id
        ).order_by(AuditLog.timestamp.asc()).all()

        return [
            {
                "id": l.id,
                "case_id": l.case_id,
                "agent_name": l.agent_name,
                "event": l.event,
                "decision": l.decision,
                "reason": l.reason,
                "timestamp": l.timestamp.isoformat(),
            }
            for l in logs
        ]

    @staticmethod
    def get_case_timeline(db: Session, case_id: str) -> List[Dict[str, Any]]:
        """
        Generate simplified, human-readable timeline events for UI visualization.

        Args:
            db: Database session
            case_id: Case ID string

        Returns:
            List of simplified stage timeline dicts
        """
        logs = db.query(AuditLog).filter(
            AuditLog.case_id == case_id
        ).order_by(AuditLog.timestamp.asc()).all()

        timeline = []
        for log in logs:
            stage = "EVENT"
            if "DETECT" in log.event.upper():
                stage = "DETECTED"
            elif "DIAGNOS" in log.event.upper():
                stage = "DIAGNOSED"
            elif "DECISION" in log.event.upper() or "RECOMMEND" in log.event.upper():
                stage = "DECISION_MADE"
            elif "POLICY" in log.event.upper():
                stage = "POLICY_CHECKED"
            elif "ACTION" in log.event.upper() or "EXECUTE" in log.event.upper():
                stage = "ACTION"
            elif "RECOVER" in log.decision.upper() or "RECOVER" in log.event.upper():
                stage = "RECOVERED"
            elif "ESCALAT" in log.decision.upper():
                stage = "ESCALATED"
            elif "STOP" in log.decision.upper():
                stage = "STOPPED"

            description = f"{log.event}: {log.decision}"
            if log.reason:
                description += f" ({log.reason})"

            timeline.append({
                "timestamp": log.timestamp.isoformat(),
                "stage": stage,
                "agent": log.agent_name,
                "description": description,
            })

        return timeline
