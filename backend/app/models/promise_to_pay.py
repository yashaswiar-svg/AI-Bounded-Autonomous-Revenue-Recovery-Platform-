"""
Promise to Pay model for REVIVE AI.
Represents a customer's promise to pay a failed payment.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.database.base import Base


class PromiseToPay(Base):
    """
    PromiseToPay table for storing promises made by customers to pay outstanding amounts.
    """
    __tablename__ = "promise_to_pay"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    customer_id = Column(String(255), ForeignKey("customers.customer_id"), nullable=False, index=True)
    case_id = Column(String(255), ForeignKey("recovery_cases.case_id"), nullable=False, index=True)
    
    # Promise details
    amount = Column(Float, nullable=False)
    promised_date = Column(DateTime, nullable=False)
    
    # Status
    status = Column(String(50), nullable=False, default="PENDING")  # PENDING, COMPLETED, BROKEN, CANCELLED
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    customer = relationship("Customer", back_populates="promises_to_pay")
    recovery_case = relationship("RecoveryCase", back_populates="promises_to_pay")
    
    # Indexes
    __table_args__ = (
        Index('idx_promise_to_pay_customer_id', 'customer_id'),
        Index('idx_promise_to_pay_case_id', 'case_id'),
        Index('idx_promise_to_pay_status', 'status'),
        Index('idx_promise_to_pay_created_at', 'created_at'),
    )
    
    def __repr__(self) -> str:
        return f"<PromiseToPay(id={self.id}, case_id={self.case_id}, status={self.status})>"
