"""
Health check API endpoints for REVIVE AI.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db, check_db_connection
from app.schemas.schemas import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """
    Health check endpoint that verifies both application and database connectivity.
    
    Returns:
        HealthResponse: Status information including database connection status
    """
    # Check database connection
    db_status = "connected" if check_db_connection() else "disconnected"
    
    return HealthResponse(
        status="healthy",
        service="revive-ai",
        database=db_status,
    )
