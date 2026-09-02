"""
CLI seed script for seeding demo dataset for REVIVE AI platform.
Usage: python -m app.seed_demo
"""

import sys
from app.database.database import init_db, SessionLocal
from app.database.seed import seed_database

def main():
    print("=" * 60)
    print("REVIVE AI — Demo Dataset Seeding Script")
    print("=" * 60)

    try:
        init_db()
        db = SessionLocal()
        print("Seeding synthetic customer, payment, and recovery case data...")
        counts = seed_database(db)
        db.close()

        print("[OK] Demo Seeding Completed Successfully!")
        print(f"  - Customers: {counts['customers']}")
        print(f"  - Payments: {counts['payments']}")
        print(f"  - Recovery Cases: {counts['recovery_cases']}")
        print("=" * 60)
    except Exception as e:
        print(f"[ERROR] Seeding failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
