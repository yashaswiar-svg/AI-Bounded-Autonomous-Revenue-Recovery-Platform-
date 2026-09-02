"""
Recovery analysis and agent workflow API endpoints.
Provides recovery case management, execution, audit history, and financial metrics.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.recovery_case import RecoveryCase
from app.schemas.schemas import (
    RecoveryAnalysisSummary,
    RecoveryOpportunitiesResponse,
    RecoveryCaseDetailsResponse,
    RevenueSummaryResponse,
    CaseRunResponse,
    BatchRunRequest,
    BatchRunResponse,
    RecoveryMetricsResponse,
    TimelineEventItem,
    AuditLogResponse,
    EscalationRequest,
)
from app.services.recovery_analysis_service import RecoveryAnalysisService
from app.services.audit_service import AuditService
from app.agents.agent_orchestrator import AgentOrchestrator
from app.agents.escalation_agent import EscalationAgent


router = APIRouter(prefix="/api/recovery", tags=["Recovery Analysis & Workflows"])


@router.post("/analyze", response_model=RecoveryAnalysisSummary)
async def analyze_failed_payments(db: Session = Depends(get_db)):
    """
    Analyze all failed payments and create recovery cases with ML predictions.
    Idempotent: Running multiple times doesn't create duplicate cases.
    """
    try:
        result = RecoveryAnalysisService.analyze_failed_payments(db)
        return RecoveryAnalysisSummary(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/opportunities", response_model=RecoveryOpportunitiesResponse)
async def get_recovery_opportunities(
    risk_level: str = Query(None, description="Filter by risk level: HIGH, MEDIUM, LOW"),
    status: str = Query(None, description="Filter by status: OPEN, IN_PROGRESS, RECOVERED, ESCALATED, STOPPED"),
    min_amount: float = Query(None, description="Minimum amount at risk"),
    max_amount: float = Query(None, description="Maximum amount at risk"),
    limit: int = Query(100, ge=1, le=1000, description="Number of results per page"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """
    Get recovery opportunities sorted by expected recovery value (descending).
    """
    try:
        result = RecoveryAnalysisService.get_recovery_opportunities(
            db,
            risk_level=risk_level,
            status=status,
            min_amount=min_amount,
            max_amount=max_amount,
            limit=limit,
            offset=offset
        )
        return RecoveryOpportunitiesResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/opportunities/{case_id}", response_model=RecoveryCaseDetailsResponse)
async def get_case_details(
    case_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific recovery case.
    """
    try:
        result = RecoveryAnalysisService.get_case_details(db, case_id)
        return RecoveryCaseDetailsResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/revenue-summary", response_model=RevenueSummaryResponse)
async def get_revenue_summary(db: Session = Depends(get_db)):
    """
    Get revenue at risk and expected recovery summary across open recovery cases.
    """
    try:
        result = RecoveryAnalysisService.get_revenue_summary(db)
        return RevenueSummaryResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Phase 3 Agent Endpoints ====================

@router.post("/cases/{case_id}/run", response_model=CaseRunResponse)
async def run_recovery_case(
    case_id: str,
    db: Session = Depends(get_db)
):
    """
    Execute full bounded AI recovery workflow for a single case.
    Runs diagnosis, policy check, action execution, and observation until resolution or stop.
    """
    try:
        existing = db.query(RecoveryCase).filter(RecoveryCase.case_id == case_id).first()
        if not existing:
            raise HTTPException(status_code=404, detail=f"Recovery case '{case_id}' not found.")
        if existing.status == "RECOVERED":
            raise HTTPException(status_code=409, detail="This recovery case has already been completed.")

        result = AgentOrchestrator.run_recovery_case(db, case_id=case_id)
        return CaseRunResponse(**result)
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cases/{case_id}/next-action", response_model=CaseRunResponse)
async def run_next_action(
    case_id: str,
    db: Session = Depends(get_db)
):
    """
    Execute exactly one action step for a recovery case.
    Useful for interactive demo walkthroughs.
    """
    try:
        existing = db.query(RecoveryCase).filter(RecoveryCase.case_id == case_id).first()
        if not existing:
            raise HTTPException(status_code=404, detail=f"Recovery case '{case_id}' not found.")
        if existing.status == "RECOVERED":
            raise HTTPException(status_code=409, detail="This recovery case has already been completed.")

        result = AgentOrchestrator.run_single_step(db, case_id=case_id)
        return CaseRunResponse(
            case_id=result["case_id"],
            final_status=result["status"],
            action_taken=result["action_taken"],
            amount_recovered=result["amount_recovered"],
            next_action=result["next_action"],
            message=result.get("result"),
        )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cases/{case_id}/escalate", response_model=dict)
async def escalate_case(
    case_id: str,
    req: Optional[EscalationRequest] = None,
    db: Session = Depends(get_db)
):
    """
    Manually escalate a recovery case for human review.
    """
    try:
        case = db.query(RecoveryCase).filter(RecoveryCase.case_id == case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail=f"Recovery case '{case_id}' not found.")

        reason = req.reason if req and req.reason else "Manual escalation requested via API."
        res = EscalationAgent.escalate_case(db, case, reason=reason, escalated_by="UserAPI")
        return res
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cases/{case_id}/stop", response_model=dict)
async def stop_case(
    case_id: str,
    db: Session = Depends(get_db)
):
    """
    Stop automated recovery workflow for a specific case.
    """
    try:
        case = db.query(RecoveryCase).filter(RecoveryCase.case_id == case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail=f"Recovery case '{case_id}' not found.")

        if case.status == "RECOVERED":
            return {"case_id": case.case_id, "status": "RECOVERED", "message": "Case is already RECOVERED. Status preserved."}

        previous = case.status
        case.status = "STOPPED"
        AuditService.log_event(db, case.case_id, "WORKFLOW_STOPPED", "STOPPED", agent_name="UserAPI", reason="Stopped by API command.")
        db.commit()

        return {"case_id": case.case_id, "previous_status": previous, "final_status": "STOPPED", "message": "Automation stopped."}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cases/{case_id}/audit", response_model=List[dict])
async def get_case_audit_history(
    case_id: str,
    db: Session = Depends(get_db)
):
    """
    Get full chronological audit trail log for a recovery case.
    """
    try:
        case = db.query(RecoveryCase).filter(RecoveryCase.case_id == case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail=f"Recovery case '{case_id}' not found.")

        return AuditService.get_case_audit_logs(db, case_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cases/{case_id}/timeline", response_model=List[TimelineEventItem])
async def get_case_timeline(
    case_id: str,
    db: Session = Depends(get_db)
):
    """
    Get simplified stage timeline for a recovery case.
    """
    try:
        case = db.query(RecoveryCase).filter(RecoveryCase.case_id == case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail=f"Recovery case '{case_id}' not found.")

        timeline = AuditService.get_case_timeline(db, case_id)
        return [TimelineEventItem(**t) for t in timeline]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/run-batch", response_model=BatchRunResponse)
async def run_batch_recovery(
    req: BatchRunRequest,
    db: Session = Depends(get_db)
):
    """
    Execute batch recovery workflow across up to `limit` (max 500) eligible cases.
    """
    try:
        res = AgentOrchestrator.run_batch_recovery(db, limit=req.limit)
        return BatchRunResponse(**res)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics", response_model=RecoveryMetricsResponse)
async def get_recovery_metrics(db: Session = Depends(get_db)):
    """
    Get comprehensive recovery metrics including ACTUAL MONEY RECOVERED.
    """
    try:
        res = RecoveryAnalysisService.get_recovery_metrics(db)
        return RecoveryMetricsResponse(**res)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance-chart", response_model=List[dict])
async def get_performance_chart(db: Session = Depends(get_db)):
    """
    Get revenue comparison data by risk tier for visualization.
    """
    try:
        return RecoveryAnalysisService.get_performance_chart_data(db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/action-performance", response_model=List[dict])
async def get_action_performance(db: Session = Depends(get_db)):
    """
    Get recovery action success rate metrics.
    """
    try:
        return RecoveryAnalysisService.get_action_performance_data(db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
