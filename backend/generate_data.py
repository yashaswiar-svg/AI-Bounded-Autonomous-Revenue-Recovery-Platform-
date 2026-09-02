"""
Synthetic data generator for REVIVE AI.
Generates 5,000 customers and 10,000 payments with realistic Indian market data.
Also exports data to CSV for further analysis.
"""

import csv
import random
from datetime import datetime, timedelta
from typing import List, Tuple, Dict
from faker import Faker
import pandas as pd
import numpy as np

# Initialize Faker with Indian locale
fake = Faker('en_IN')

# ==================== Configuration ====================

NUM_CUSTOMERS = 5000
NUM_PAYMENTS = 10000

# Payment status distribution
PAYMENT_STATUS_DIST = {
    "SUCCESS": 0.70,      # 70%
    "FAILED": 0.25,       # 25%
    "PENDING": 0.05,      # 5%
}

# Failure reasons for failed payments
FAILURE_REASONS = [
    "INSUFFICIENT_FUNDS",
    "CARD_EXPIRED",
    "BANK_DECLINED",
    "NETWORK_ERROR",
    "MANDATE_FAILURE",
    "CHECKOUT_ABANDONMENT",
    "OTHER",
]

# Payment methods
PAYMENT_METHODS = [
    "CARD",
    "UPI",
    "BANK_TRANSFER",
    "DIRECT_DEBIT",
    "WALLET",
]

# Realistic Indian payment amounts (in INR)
REALISTIC_AMOUNTS = [
    199, 299, 399, 499, 599, 699, 799, 899, 999,
    1499, 1999, 2499, 2999, 3999, 4999,
    9999, 14999, 19999, 24999, 29999, 49999,
    99999, 199999
]

CUSTOMER_TYPES = ["INDIVIDUAL", "BUSINESS"]


# ==================== Helper Functions ====================

def generate_customer_id() -> str:
    """Generate a unique customer ID."""
    return f"CUST_{random.randint(100000, 999999)}"


def generate_payment_id() -> str:
    """Generate a unique payment ID."""
    return f"PAY_{datetime.now().strftime('%Y%m%d')}_{random.randint(100000, 999999)}"


def get_random_date(days_back: int = 365) -> datetime:
    """Get a random datetime within the last N days."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    random_seconds = random.randint(0, int((end_date - start_date).total_seconds()))
    return start_date + timedelta(seconds=random_seconds)


def get_realistic_failure_reason(payment_method: str, retry_count: int) -> Tuple[str, int]:
    """
    Get a realistic failure reason based on payment method and retry attempts.
    Returns (failure_reason, retry_count_adjustment)
    """
    if retry_count == 0:
        # First failures
        if payment_method == "CARD":
            reasons = ["INSUFFICIENT_FUNDS", "CARD_EXPIRED", "BANK_DECLINED", "NETWORK_ERROR"]
        elif payment_method == "UPI":
            reasons = ["INSUFFICIENT_FUNDS", "NETWORK_ERROR", "CHECKOUT_ABANDONMENT"]
        elif payment_method == "BANK_TRANSFER":
            reasons = ["INSUFFICIENT_FUNDS", "BANK_DECLINED", "NETWORK_ERROR"]
        elif payment_method == "DIRECT_DEBIT":
            reasons = ["INSUFFICIENT_FUNDS", "MANDATE_FAILURE", "BANK_DECLINED"]
        else:  # WALLET
            reasons = ["INSUFFICIENT_FUNDS", "CHECKOUT_ABANDONMENT", "OTHER"]
        
        return random.choice(reasons), 0
    else:
        # Retries
        if payment_method == "CARD" and retry_count > 1:
            return "CARD_EXPIRED", retry_count
        elif payment_method == "DIRECT_DEBIT":
            return "MANDATE_FAILURE", retry_count
        else:
            return "INSUFFICIENT_FUNDS", retry_count


def generate_customer_data() -> List[Dict]:
    """Generate synthetic customer data with guaranteed unique IDs."""
    customers = []
    
    for i in range(NUM_CUSTOMERS):
        # Generate guaranteed unique customer ID
        customer_id = f"CUST_{i+1:06d}"  # CUST_000001, CUST_000002, etc.
        
        # Generate realistic customer history
        total_payments = random.randint(1, 50)
        successful_payments = int(total_payments * random.uniform(0.3, 0.95))
        success_rate = successful_payments / total_payments if total_payments > 0 else 0.0
        
        # Calculate lifetime value based on successful payments
        avg_transaction = random.choice(REALISTIC_AMOUNTS)
        lifetime_value = successful_payments * avg_transaction * random.uniform(0.7, 1.3)
        
        customer = {
            "customer_id": customer_id,
            "name": fake.name(),
            "email": fake.email(),
            "phone": fake.phone_number()[:20],  # Truncate to field length
            "customer_type": random.choice(CUSTOMER_TYPES),
            "lifetime_value": round(lifetime_value, 2),
            "previous_success_rate": round(success_rate, 2),
            "total_payments": total_payments,
            "successful_payments": successful_payments,
            "opted_out": random.random() < 0.05,  # 5% opted out
            "created_at": get_random_date(days_back=730),  # Up to 2 years old
        }
        customers.append(customer)
    
    return customers


def generate_payment_data(customers: List[Dict]) -> List[Dict]:
    """Generate synthetic payment data with guaranteed unique IDs."""
    payments = []
    
    for i in range(NUM_PAYMENTS):
        customer = random.choice(customers)
        
        # Generate guaranteed unique payment ID
        payment_id = f"PAY_{i+1:08d}"  # PAY_00000001, PAY_00000002, etc.
        
        # Determine payment status based on distribution
        rand_val = random.random()
        if rand_val < PAYMENT_STATUS_DIST["SUCCESS"]:
            status = "SUCCESS"
            failure_reason = "NONE"
            retry_count = 0
            days_overdue = 0
        elif rand_val < PAYMENT_STATUS_DIST["SUCCESS"] + PAYMENT_STATUS_DIST["FAILED"]:
            status = "FAILED"
            retry_count = random.randint(0, 4)
            failure_reason, retry_count = get_realistic_failure_reason(
                random.choice(PAYMENT_METHODS), retry_count
            )
            days_overdue = random.randint(1, 90) if status == "FAILED" else 0
        else:
            status = "PENDING"
            failure_reason = "NONE"
            retry_count = 0
            days_overdue = 0
        
        payment_date = get_random_date(days_back=365)
        amount = random.choice(REALISTIC_AMOUNTS)
        
        payment = {
            "payment_id": payment_id,
            "customer_id": customer["customer_id"],
            "amount": amount,
            "currency": "INR",
            "payment_method": random.choice(PAYMENT_METHODS),
            "payment_date": payment_date,
            "status": status,
            "failure_reason": failure_reason,
            "retry_count": retry_count,
            "subscription_id": f"SUB_{random.randint(100000, 999999)}" if random.random() < 0.3 else None,
            "days_overdue": days_overdue,
            "created_at": payment_date,
            # Add customer metrics for CSV export
            "total_payments": customer["total_payments"],
            "successful_payments": customer["successful_payments"],
            "previous_success_rate": customer["previous_success_rate"],
            "lifetime_value": customer["lifetime_value"],
        }
        payments.append(payment)
    
    return payments


def export_to_csv(payments: List[Dict], filepath: str) -> None:
    """Export payment data to CSV."""
    import os
    
    # Create directory if it doesn't exist
    directory = os.path.dirname(filepath)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)
    
    df = pd.DataFrame(payments)
    
    # Select relevant columns for CSV
    csv_columns = [
        "customer_id",
        "payment_id",
        "amount",
        "currency",
        "payment_method",
        "payment_date",
        "status",
        "failure_reason",
        "retry_count",
        "subscription_id",
        "days_overdue",
        "total_payments",
        "successful_payments",
        "previous_success_rate",
        "lifetime_value",
    ]
    
    df[csv_columns].to_csv(filepath, index=False)
    print(f"✓ Exported {len(df)} payments to {filepath}")


def generate_all_data() -> Tuple[List[Dict], List[Dict]]:
    """Generate all synthetic data."""
    print("=" * 60)
    print("REVIVE AI - SYNTHETIC DATA GENERATOR")
    print("=" * 60)
    
    print(f"\n📊 Generating {NUM_CUSTOMERS} customers...")
    customers = generate_customer_data()
    print(f"✓ Generated {len(customers)} customers")
    
    print(f"\n📊 Generating {NUM_PAYMENTS} payments...")
    payments = generate_payment_data(customers)
    print(f"✓ Generated {len(payments)} payments")
    
    # Export to CSV
    print(f"\n📁 Exporting data to CSV...")
    export_to_csv(payments, "backend/data/payments.csv")
    
    # Print statistics
    print("\n" + "=" * 60)
    print("DATA STATISTICS")
    print("=" * 60)
    
    success_count = sum(1 for p in payments if p["status"] == "SUCCESS")
    failed_count = sum(1 for p in payments if p["status"] == "FAILED")
    pending_count = sum(1 for p in payments if p["status"] == "PENDING")
    
    total_value = sum(p["amount"] for p in payments)
    failed_value = sum(p["amount"] for p in payments if p["status"] == "FAILED")
    
    print(f"\nPayment Status Distribution:")
    print(f"  SUCCESS: {success_count} ({success_count/len(payments)*100:.1f}%)")
    print(f"  FAILED:  {failed_count} ({failed_count/len(payments)*100:.1f}%)")
    print(f"  PENDING: {pending_count} ({pending_count/len(payments)*100:.1f}%)")
    
    print(f"\nFinancial Summary:")
    print(f"  Total Transaction Value: ₹{total_value:,.2f}")
    print(f"  Failed Revenue at Risk:  ₹{failed_value:,.2f}")
    print(f"  Recovery Potential:      ₹{failed_value:,.2f}")
    
    print(f"\nCustomer Statistics:")
    print(f"  Total Customers:    {len(customers)}")
    print(f"  Avg Transactions:   {np.mean([c['total_payments'] for c in customers]):.1f}")
    print(f"  Avg Success Rate:   {np.mean([c['previous_success_rate'] for c in customers]):.1%}")
    print(f"  Avg Lifetime Value: ₹{np.mean([c['lifetime_value'] for c in customers]):,.2f}")
    
    print("\n" + "=" * 60)
    print("✓ Data generation complete!")
    print("=" * 60 + "\n")
    
    return customers, payments


if __name__ == "__main__":
    customers, payments = generate_all_data()
