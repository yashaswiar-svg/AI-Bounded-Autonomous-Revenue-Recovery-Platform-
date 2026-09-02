"""
Database seeding script for REVIVE AI.
Initializes database with synthetic customer and payment data.
"""

import sys
import os
import random
from datetime import datetime, timedelta
from typing import List, Dict

# Add backend directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.database.database import SessionLocal, init_db, engine, check_db_connection
from app.database.base import Base
# Import all models to ensure proper registration
from app.models import Customer, Payment, RecoveryCase, RecoveryAction, AuditLog, PromiseToPay
from generate_data import generate_all_data, get_random_date


# Risk assessment mapping based on failure reason and customer history
RISK_ASSESSMENT = {
    "INSUFFICIENT_FUNDS": {"HIGH": 0.4, "MEDIUM": 0.4, "LOW": 0.2},
    "CARD_EXPIRED": {"HIGH": 0.2, "MEDIUM": 0.3, "LOW": 0.5},
    "BANK_DECLINED": {"HIGH": 0.5, "MEDIUM": 0.3, "LOW": 0.2},
    "NETWORK_ERROR": {"HIGH": 0.1, "MEDIUM": 0.3, "LOW": 0.6},
    "MANDATE_FAILURE": {"HIGH": 0.3, "MEDIUM": 0.4, "LOW": 0.3},
    "CHECKOUT_ABANDONMENT": {"HIGH": 0.2, "MEDIUM": 0.5, "LOW": 0.3},
    "OTHER": {"HIGH": 0.3, "MEDIUM": 0.4, "LOW": 0.3},
}


def get_risk_level_and_probability(failure_reason: str, success_rate: float) -> tuple:
    """
    Determine risk level and recovery probability based on failure reason and customer history.
    """
    # Adjust probabilities based on customer success rate
    if success_rate > 0.8:
        risk_distribution = {"HIGH": 0.1, "MEDIUM": 0.3, "LOW": 0.6}
    elif success_rate > 0.5:
        risk_distribution = {"HIGH": 0.3, "MEDIUM": 0.4, "LOW": 0.3}
    else:
        risk_distribution = {"HIGH": 0.6, "MEDIUM": 0.3, "LOW": 0.1}
    
    # Pick risk level
    risk_level = random.choices(
        list(risk_distribution.keys()),
        weights=list(risk_distribution.values()),
        k=1
    )[0]
    
    # Recovery probability based on risk level
    if risk_level == "HIGH":
        recovery_prob = random.uniform(0.2, 0.5)
    elif risk_level == "MEDIUM":
        recovery_prob = random.uniform(0.5, 0.75)
    else:
        recovery_prob = random.uniform(0.75, 0.95)
    
    return risk_level, recovery_prob


def create_recovery_cases(db: Session, payments: List[Payment], customers_map: Dict) -> int:
    """
    Create recovery cases for all failed payments.
    Returns the count of created recovery cases.
    """
    recovery_cases_created = 0
    
    for idx, payment in enumerate(payments):
        if payment.status == "FAILED":
            # Get customer info
            customer = customers_map.get(payment.customer_id)
            if not customer:
                continue
            
            # Generate unique case ID using payment index
            case_id = f"CASE_{datetime.now().strftime('%Y%m%d')}_{payment.id:08d}_{idx:05d}"
            
            # Determine risk level and recovery probability
            risk_level, recovery_prob = get_risk_level_and_probability(
                payment.failure_reason,
                customer.previous_success_rate
            )
            
            # Calculate expected recovery value
            expected_recovery = payment.amount * recovery_prob
            
            # Create recovery case
            recovery_case = RecoveryCase(
                case_id=case_id,
                payment_id=payment.id,
                customer_id=payment.customer_id,
                amount_at_risk=payment.amount,
                recovery_probability=round(recovery_prob, 2),
                expected_recovery_value=round(expected_recovery, 2),
                risk_level=risk_level,
                diagnosis=f"Payment failed due to {payment.failure_reason}",
                recommended_action="RETRY_PAYMENT",
                current_action=None,
                status="OPEN",
                attempts=0,
                contact_attempts=0,
                next_action_at=datetime.utcnow() + timedelta(hours=random.randint(1, 72)),
                created_at=payment.created_at,
            )
            
            db.add(recovery_case)
            recovery_cases_created += 1
    
    db.commit()
    return recovery_cases_created


def clear_existing_data(db: Session) -> None:
    """Clear existing demo data from database."""
    print("🗑️  Clearing existing data...")
    
    # Delete in order to respect foreign keys
    db.query(RecoveryCase).delete()
    db.query(Payment).delete()
    db.query(Customer).delete()
    db.commit()
    
    print("✓ Existing data cleared")


def insert_customers(db: Session, customers_data: List[Dict]) -> List[Customer]:
    """Insert customers into database."""
    print(f"\n📝 Inserting {len(customers_data)} customers into database...")
    
    customers = []
    for customer_data in customers_data:
        customer = Customer(
            customer_id=customer_data["customer_id"],
            name=customer_data["name"],
            email=customer_data["email"],
            phone=customer_data["phone"],
            customer_type=customer_data["customer_type"],
            lifetime_value=customer_data["lifetime_value"],
            previous_success_rate=customer_data["previous_success_rate"],
            total_payments=customer_data["total_payments"],
            successful_payments=customer_data["successful_payments"],
            opted_out=customer_data["opted_out"],
            created_at=customer_data["created_at"],
        )
        customers.append(customer)
        db.add(customer)
    
    db.commit()
    print(f"✓ Inserted {len(customers)} customers")
    return customers


def insert_payments(db: Session, payments_data: List[Dict]) -> List[Payment]:
    """Insert payments into database."""
    print(f"\n📝 Inserting {len(payments_data)} payments into database...")
    
    payments = []
    for payment_data in payments_data:
        payment = Payment(
            payment_id=payment_data["payment_id"],
            customer_id=payment_data["customer_id"],
            amount=payment_data["amount"],
            currency=payment_data["currency"],
            payment_method=payment_data["payment_method"],
            payment_date=payment_data["payment_date"],
            status=payment_data["status"],
            failure_reason=payment_data["failure_reason"],
            retry_count=payment_data["retry_count"],
            subscription_id=payment_data["subscription_id"],
            days_overdue=payment_data["days_overdue"],
            created_at=payment_data["created_at"],
        )
        payments.append(payment)
        db.add(payment)
    
    db.commit()
    print(f"✓ Inserted {len(payments)} payments")
    return payments


def seed_database() -> None:
    """Main seeding function."""
    print("=" * 70)
    print("REVIVE AI - DATABASE SEEDING")
    print("=" * 70)
    
    # Check database connection
    print("\n🔌 Checking database connection...")
    if not check_db_connection():
        print("❌ Database connection failed!")
        return
    print("✓ Database connection successful")
    
    # Initialize database (create tables)
    print("\n🏗️  Initializing database schema...")
    init_db()
    print("✓ Database schema initialized")
    
    # Get database session
    db = SessionLocal()
    
    try:
        # Clear existing data
        clear_existing_data(db)
        
        # Generate synthetic data
        print("\n" + "=" * 70)
        print("GENERATING SYNTHETIC DATA")
        print("=" * 70)
        customers_data, payments_data = generate_all_data()
        
        # Insert customers
        customers = insert_customers(db, customers_data)
        
        # Create customers map for quick lookup
        customers_map = {c.customer_id: c for c in customers}
        
        # Insert payments
        payments = insert_payments(db, payments_data)
        
        # Create recovery cases for failed payments
        print("\n📋 Creating recovery cases for failed payments...")
        recovery_cases_created = create_recovery_cases(db, payments, customers_map)
        print(f"✓ Created {recovery_cases_created} recovery cases")
        
        # Print summary
        print("\n" + "=" * 70)
        print("DATABASE SEEDING COMPLETE - SUMMARY")
        print("=" * 70)
        
        # Payment statistics
        success_payments = sum(1 for p in payments if p.status == "SUCCESS")
        failed_payments = sum(1 for p in payments if p.status == "FAILED")
        pending_payments = sum(1 for p in payments if p.status == "PENDING")
        
        print(f"\n📊 Customers:")
        print(f"   Total: {len(customers)}")
        
        print(f"\n📊 Payments:")
        print(f"   Total: {len(payments)}")
        print(f"   Success: {success_payments} ({success_payments/len(payments)*100:.1f}%)")
        print(f"   Failed: {failed_payments} ({failed_payments/len(payments)*100:.1f}%)")
        print(f"   Pending: {pending_payments} ({pending_payments/len(payments)*100:.1f}%)")
        
        # Financial statistics
        total_value = sum(p.amount for p in payments)
        success_value = sum(p.amount for p in payments if p.status == "SUCCESS")
        failed_value = sum(p.amount for p in payments if p.status == "FAILED")
        pending_value = sum(p.amount for p in payments if p.status == "PENDING")
        
        print(f"\n💰 Financial Summary:")
        print(f"   Total Transaction Value: ₹{total_value:,.2f}")
        print(f"   Successful: ₹{success_value:,.2f} ({success_value/total_value*100:.1f}%)")
        print(f"   Failed (at risk): ₹{failed_value:,.2f} ({failed_value/total_value*100:.1f}%)")
        print(f"   Pending: ₹{pending_value:,.2f} ({pending_value/total_value*100:.1f}%)")
        
        print(f"\n📋 Recovery Cases:")
        print(f"   Created: {recovery_cases_created}")
        
        print("\n" + "=" * 70)
        print("✅ Database seeding successful!")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
