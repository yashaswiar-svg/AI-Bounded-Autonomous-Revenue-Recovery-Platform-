"""
Audit Log model for REVIVE AI.
Records all AI decisions and system events.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.database.base import Base


class AuditLog(Base):
    """
    AuditLog table for recording all AI decisions and system events.
    """
    __tablename__ = "audit_logs"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to recovery case
    case_id = Column(String(255), ForeignKey("recovery_cases.case_id"), nullable=False, index=True)
    
    # Agent and event information
    agent_name = Column(String(255), nullable=True)
    event = Column(String(500), nullable=False)
    
    # Decision information
    decision = Column(String(500), nullable=False)
    reason = Column(String(1000), nullable=True)
    
    # Timestamp
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    # Relationships
    recovery_case = relationship("RecoveryCase", back_populates="audit_logs")
    
    # Indexes
    __table_args__ = (
        Index('idx_audit_log_case_id', 'case_id'),
        Index('idx_audit_log_timestamp', 'timestamp'),
    )
    
    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, case_id={self.case_id}, event={self.event})>"
