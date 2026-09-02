"""
Recovery Case model for REVIVE AI.
Represents a recovery case for a failed payment.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.database.base import Base


class RecoveryCase(Base):
    """
    RecoveryCase table for storing recovery case data.
    Each recovery case is associated with a failed payment.
    """
    __tablename__ = "recovery_cases"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Case identifiers
    case_id = Column(String(255), unique=True, nullable=False, index=True)
    
    # Foreign keys
    payment_id = Column(Integer, ForeignKey("payments.id"), nullable=False, index=True)
    customer_id = Column(String(255), ForeignKey("customers.customer_id"), nullable=False, index=True)
    
    # Case financial data
    amount_at_risk = Column(Float, nullable=False)
    recovery_probability = Column(Float, nullable=False, default=0.0)  # 0.0 to 1.0
    expected_recovery_value = Column(Float, nullable=False, default=0.0)
    
    # Risk assessment
    risk_level = Column(String(20), nullable=False)  # HIGH, MEDIUM, LOW
    
    # Diagnosis and action planning
    diagnosis = Column(String(500), nullable=True)
    recommended_action = Column(String(100), nullable=True)  # Enum of actions
    current_action = Column(String(100), nullable=True)
    
    # Case status
    status = Column(String(50), nullable=False, default="OPEN")  # OPEN, IN_PROGRESS, RECOVERED, ESCALATED, STOPPED
    
    # Action tracking
    attempts = Column(Integer, nullable=False, default=0)
    contact_attempts = Column(Integer, nullable=False, default=0)
    next_action_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    resolved_at = Column(DateTime, nullable=True)
    
    # Relationships
    payment = relationship("Payment", back_populates="recovery_case")
    customer = relationship("Customer", back_populates="recovery_cases")
    recovery_actions = relationship("RecoveryAction", back_populates="recovery_case", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="recovery_case", cascade="all, delete-orphan")
    promises_to_pay = relationship("PromiseToPay", back_populates="recovery_case", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_recovery_case_payment_id', 'payment_id'),
        Index('idx_recovery_case_customer_id', 'customer_id'),
        Index('idx_recovery_case_status', 'status'),
        Index('idx_recovery_case_created_at', 'created_at'),
    )
    
    def __repr__(self) -> str:
        return f"<RecoveryCase(id={self.id}, case_id={self.case_id}, status={self.status})>"
