"""
Recovery Action model for REVIVE AI.
Represents an action taken in a recovery case.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.database.base import Base


class RecoveryAction(Base):
    """
    RecoveryAction table for storing actions taken in recovery cases.
    """
    __tablename__ = "recovery_actions"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to recovery case
    case_id = Column(String(255), ForeignKey("recovery_cases.case_id"), nullable=False, index=True)
    
    # Action type
    action_type = Column(String(50), nullable=False)
    # RETRY_PAYMENT, SEND_EMAIL, SEND_WHATSAPP, SEND_SMS, REQUEST_CARD_UPDATE, CREATE_PROMISE_TO_PAY, ESCALATE_HUMAN, STOP
    
    # Action channel
    channel = Column(String(50), nullable=True)  # EMAIL, SMS, WHATSAPP, SYSTEM, etc.
    
    # Action status
    action_status = Column(String(50), nullable=False, default="PENDING")  # PENDING, EXECUTED, FAILED, CANCELLED
    
    # Reason for action or failure
    reason = Column(String(500), nullable=True)
    
    # Execution timestamp
    executed_at = Column(DateTime, nullable=True)
    
    # Result or outcome
    result = Column(String(500), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    # Relationships
    recovery_case = relationship("RecoveryCase", back_populates="recovery_actions")
    
    # Indexes
    __table_args__ = (
        Index('idx_recovery_action_case_id', 'case_id'),
        Index('idx_recovery_action_status', 'action_status'),
        Index('idx_recovery_action_created_at', 'created_at'),
    )
    
    def __repr__(self) -> str:
        return f"<RecoveryAction(id={self.id}, action_type={self.action_type}, status={self.action_status})>"
