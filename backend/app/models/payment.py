"""
Payment model for REVIVE AI.
Represents a payment transaction in the system.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.database.base import Base


class Payment(Base):
    """
    Payment table for storing payment transaction data.
    """
    __tablename__ = "payments"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Payment identifiers
    payment_id = Column(String(255), unique=True, nullable=False, index=True)
    
    # Foreign key to customer
    customer_id = Column(String(255), ForeignKey("customers.customer_id"), nullable=False, index=True)
    
    # Payment amount and currency
    amount = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="INR")
    
    # Payment method
    payment_method = Column(String(50), nullable=False)  # CARD, UPI, BANK_TRANSFER, DIRECT_DEBIT, WALLET
    
    # Payment dates
    payment_date = Column(DateTime, nullable=False, index=True)
    
    # Payment status
    status = Column(String(50), nullable=False, default="PENDING")  # SUCCESS, FAILED, PENDING, REFUNDED
    
    # Failure information
    failure_reason = Column(String(100), nullable=False, default="NONE")
    # NONE, INSUFFICIENT_FUNDS, CARD_EXPIRED, BANK_DECLINED, NETWORK_ERROR, MANDATE_FAILURE, CHECKOUT_ABANDONMENT, OTHER
    
    # Retry information
    retry_count = Column(Integer, nullable=False, default=0)
    
    # Subscription and overdue information
    subscription_id = Column(String(255), nullable=True)
    days_overdue = Column(Integer, nullable=False, default=0)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    # Relationships
    customer = relationship("Customer", back_populates="payments")
    recovery_case = relationship("RecoveryCase", back_populates="payment", uselist=False)
    
    # Indexes
    __table_args__ = (
        Index('idx_payment_customer_id', 'customer_id'),
        Index('idx_payment_status', 'status'),
        Index('idx_payment_created_at', 'created_at'),
    )
    
    def __repr__(self) -> str:
        return f"<Payment(id={self.id}, payment_id={self.payment_id}, status={self.status})>"
