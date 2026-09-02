"""
Customer model for REVIVE AI.
Represents a customer in the recovery system.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Index
from sqlalchemy.orm import relationship

from app.database.base import Base


class Customer(Base):
    """
    Customer table for storing customer information.
    """
    __tablename__ = "customers"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Customer identifiers
    customer_id = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    phone = Column(String(20), nullable=True)
    
    # Customer classification
    customer_type = Column(String(50), nullable=False, default="INDIVIDUAL")  # INDIVIDUAL, BUSINESS
    
    # Financial metrics
    lifetime_value = Column(Float, nullable=False, default=0.0)
    previous_success_rate = Column(Float, nullable=False, default=0.0)  # 0.0 to 1.0
    
    # Payment statistics
    total_payments = Column(Integer, nullable=False, default=0)
    successful_payments = Column(Integer, nullable=False, default=0)
    
    # Preferences
    opted_out = Column(Boolean, nullable=False, default=False)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    # Relationships
    payments = relationship("Payment", back_populates="customer", cascade="all, delete-orphan")
    recovery_cases = relationship("RecoveryCase", back_populates="customer", cascade="all, delete-orphan")
    promises_to_pay = relationship("PromiseToPay", back_populates="customer", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_customer_email', 'email'),
        Index('idx_customer_created_at', 'created_at'),
    )
    
    def __repr__(self) -> str:
        return f"<Customer(id={self.id}, customer_id={self.customer_id}, name={self.name})>"
