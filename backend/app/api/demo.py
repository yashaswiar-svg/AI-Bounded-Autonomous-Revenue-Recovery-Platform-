"""
Demo reset API endpoint for REVIVE AI.
Enables resetting demo environment state for hackathon demonstrations.
Strictly forbidden in production environments.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.config import get_settings
from app.models.recovery_case import RecoveryCase
from app.models.payment import Payment
from app.models.recovery_action import RecoveryAction
from app.models.audit_log import AuditLog

router = APIRouter(prefix="/api/demo", tags=["Demo Environment Control"])


@router.post("/reset", response_model=dict)
async def reset_demo_state(db: Session = Depends(get_db)):
    """
    Reset demo dataset state for live demonstration walkthroughs.
    DISABLED when ENVIRONMENT == 'production' or DEMO_MODE == False.
    """
    settings = get_settings()

    if settings.environment == "production" or not settings.demo_mode:
        raise HTTPException(
            status_code=403,
            detail="Demo reset endpoint is strictly disabled in production environments."
        )

    try:
        # Reset recovery cases back to OPEN status
        cases = db.query(RecoveryCase).all()
        for c in cases:
            c.status = "OPEN"
            c.attempts = 0
            c.contact_attempts = 0
            c.resolved_at = None

        # Reset payment retry counts for failed payments
        payments = db.query(Payment).filter(Payment.status == "FAILED").all()
        for p in payments:
            p.retry_count = 0

        # Log reset in audit trail
        audit_reset = AuditLog(
            case_id="SYSTEM_DEMO_RESET",
            agent_name="DemoController",
            event="DEMO_RESET",
            decision="RESET_COMPLETED",
            reason="Demo state reset requested via API.",
        )
        db.add(audit_reset)

        db.commit()

        return {
            "status": "SUCCESS",
            "message": "Demo state successfully reset.",
            "cases_reset": len(cases),
            "environment": settings.environment,
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
