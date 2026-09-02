"""
Customer API endpoints for REVIVE AI.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.customer import Customer
from app.schemas.schemas import (
    CustomerResponse,
    PaginatedCustomerResponse,
)

router = APIRouter(prefix="/api/customers", tags=["customers"])


@router.get("", response_model=PaginatedCustomerResponse)
def list_customers(
    page: int = Query(1),
    page_size: int = Query(20),
    db: Session = Depends(get_db),
) -> PaginatedCustomerResponse:
    """
    Get paginated list of customers.
    
    Parameters:
        page: Page number (1-indexed), default 1
        page_size: Number of items per page, default 20, max 100
        db: Database session dependency
    
    Returns:
        PaginatedCustomerResponse: Paginated list of customers
    """
    # Validate pagination parameters
    if page < 1:
        raise HTTPException(status_code=400, detail="Page must be greater than 0")
    if page_size < 1 or page_size > 100:
        raise HTTPException(
            status_code=400, detail="Page size must be between 1 and 100"
        )
    
    # Get total count
    total = db.query(Customer).count()
    
    # Calculate offset
    offset = (page - 1) * page_size
    
    # Query customers
    customers = db.query(Customer).offset(offset).limit(page_size).all()
    
    # Calculate total pages
    pages = (total + page_size - 1) // page_size
    
    return PaginatedCustomerResponse(
        items=[CustomerResponse.from_orm(c) for c in customers],
        page=page,
        page_size=page_size,
        total=total,
        pages=pages,
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: str,
    db: Session = Depends(get_db),
) -> CustomerResponse:
    """
    Get a specific customer by customer_id.
    
    Parameters:
        customer_id: The customer ID
        db: Database session dependency
    
    Returns:
        CustomerResponse: Customer details
        
    Raises:
        HTTPException: 404 if customer not found
    """
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return CustomerResponse.from_orm(customer)
