"""
Payment API endpoints for REVIVE AI.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.payment import Payment
from app.models.customer import Customer
from app.schemas.schemas import (
    PaymentResponse,
    PaginatedPaymentResponse,
)

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.get("", response_model=PaginatedPaymentResponse)
def list_payments(
    page: int = Query(1),
    page_size: int = Query(20),
    status: Optional[str] = Query(None),
    failure_reason: Optional[str] = Query(None),
    payment_method: Optional[str] = Query(None),
    db: Session = Depends(get_db),
) -> PaginatedPaymentResponse:
    """
    Get paginated list of payments with optional filtering.
    
    Parameters:
        page: Page number (1-indexed), default 1
        page_size: Number of items per page, default 20, max 100
        status: Optional filter by payment status (SUCCESS, FAILED, PENDING, REFUNDED)
        failure_reason: Optional filter by failure reason
        payment_method: Optional filter by payment method (CARD, UPI, BANK_TRANSFER, DIRECT_DEBIT, WALLET)
        db: Database session dependency
    
    Returns:
        PaginatedPaymentResponse: Paginated list of payments
    """
    # Validate pagination parameters
    if page < 1:
        raise HTTPException(status_code=400, detail="Page must be greater than 0")
    if page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=400, detail="Page size must be between 1 and 100"
        )
    
    # Build query
    query = db.query(Payment)
    
    # Apply filters
    if status:
        query = query.filter(Payment.status == status)
    if failure_reason:
        query = query.filter(Payment.failure_reason == failure_reason)
    if payment_method:
        query = query.filter(Payment.payment_method == payment_method)
    
    # Get total count
    total = query.count()
    
    # Calculate offset
    offset = (page - 1) * page_size
    
    # Query payments
    payments = query.offset(offset).limit(page_size).all()
    
    # Calculate total pages
    pages = (total + page_size - 1) // page_size
    
    # Load customer info for each payment
    items = []
    for payment in payments:
        payment_dict = PaymentResponse.from_orm(payment).dict()
        customer = db.query(Customer).filter(
            Customer.customer_id == payment.customer_id
        ).first()
        if customer:
            payment_dict["customer"] = customer
        items.append(payment_dict)
    
    return PaginatedPaymentResponse(
        items=items,
        page=page,
        page_size=page_size,
        total=total,
        pages=pages,
    )


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(
    payment_id: str,
    db: Session = Depends(get_db),
) -> PaymentResponse:
    """
    Get a specific payment by payment_id with customer information.
    
    Parameters:
        payment_id: The payment ID
        db: Database session dependency
    
    Returns:
        PaymentResponse: Payment details with customer information
        
    Raises:
        HTTPException: 404 if payment not found
    """
    payment = db.query(Payment).filter(Payment.payment_id == payment_id).first()
    
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Load customer info
    customer = db.query(Customer).filter(
        Customer.customer_id == payment.customer_id
    ).first()
    
    response = PaymentResponse.from_orm(payment)
    if customer:
        response.customer = customer
    
    return response
