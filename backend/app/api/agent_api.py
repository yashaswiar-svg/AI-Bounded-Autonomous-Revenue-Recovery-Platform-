"""
Agent status and activity API endpoints.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.audit_log import AuditLog
from app.policies.policy_config import PolicyConfig
from app.services.llm_service import LLMService
from app.schemas.schemas import AgentStatusResponse, AgentActivityItem


router = APIRouter(prefix="/api/agent", tags=["Agent Management"])


@router.get("/status", response_model=AgentStatusResponse)
async def get_agent_status():
    """
    Get current AI agent status, AI mode (LLM or FALLBACK), and active policy configuration.
    """
    try:
        return AgentStatusResponse(
            agent="REVIVE Recovery Agent",
            status="READY",
            ai_mode=LLMService.get_ai_mode(),
            policy_engine="ACTIVE",
            max_retry_attempts=PolicyConfig.MAX_PAYMENT_RETRIES,
            max_contact_attempts=PolicyConfig.MAX_CONTACT_ATTEMPTS,
            high_value_threshold=PolicyConfig.HIGH_VALUE_THRESHOLD,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/activity", response_model=List[AgentActivityItem])
async def get_agent_activity(
    limit: int = Query(50, ge=1, le=200, description="Number of recent activities to return"),
    db: Session = Depends(get_db)
):
    """
    Get recent agent execution activity and decision logs.
    """
    try:
        logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit).all()

        return [
            AgentActivityItem(
                id=l.id,
                case_id=l.case_id,
                agent=l.agent_name,
                action=l.event,
                result=l.decision,
                reason=l.reason,
                timestamp=l.timestamp.isoformat(),
            )
            for l in logs
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
