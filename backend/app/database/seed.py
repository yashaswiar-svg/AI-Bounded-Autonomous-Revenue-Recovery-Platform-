"""
Synthetic dataset generator and seed script for REVIVE AI platform.
Creates a compact 100-case dataset for hackathon demonstration.
"""

import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase
from app.models.recovery_action import RecoveryAction
from app.models.audit_log import AuditLog
from app.models.promise_to_pay import PromiseToPay

FAILURE_REASONS = [
    "INSUFFICIENT_FUNDS",
    "CARD_EXPIRED",
    "NETWORK_ERROR",
    "BANK_DECLINED",
    "MANDATE_FAILURE",
    "CHECKOUT_ABANDONMENT",
]

PAYMENT_METHODS = ["CREDIT_CARD", "DEBIT_CARD", "UPI", "NET_BANKING", "AUTO_DEBIT"]

FIRST_NAMES = ["Aarav", "Ananya", "Rohan", "Priya", "Vikram", "Neha", "Aditya", "Kavya", "Rahul", "Pooja", "Siddharth", "Ishita"]
LAST_NAMES = ["Sharma", "Verma", "Gupta", "Patel", "Mehta", "Iyer", "Rao", "Nair", "Chopra", "Deshmukh"]
COMPANY_SUFFIXES = ["Tech", "Solutions", "Services", "Enterprises", "Labs", "Global", "Logistics", "Digital"]


def seed_database(db: Session) -> dict:
    """
    Seed database with a compact 100-case dataset for REVIVE revenue recovery presentation.
    """
    random.seed(42)

    # 1. Clear existing data
    db.query(AuditLog).delete()
    db.query(RecoveryAction).delete()
    db.query(PromiseToPay).delete()
    db.query(RecoveryCase).delete()
    db.query(Payment).delete()
    db.query(Customer).delete()
    db.commit()

    customers = []
    cases = []

    # 2. Create 50 Customers
    for i in range(1, 51):
        is_business = (i % 3 == 0)
        c_type = "BUSINESS" if is_business else "INDIVIDUAL"
        fname = random.choice(FIRST_NAMES)
        lname = random.choice(LAST_NAMES)
        name = f"{fname} {random.choice(COMPANY_SUFFIXES)}" if is_business else f"{fname} {lname}"
        cid = f"CUST_{i:04d}"

        ltv = random.choice([4999.0, 9999.0, 24999.0, 49999.0, 99999.0, 199999.0])
        prev_rate = round(random.uniform(0.65, 0.98), 2)
        total_p = random.randint(3, 20)
        succ_p = int(total_p * prev_rate)

        customer = Customer(
            customer_id=cid,
            name=name,
            email=f"{cid.lower()}@example.com",
            phone=f"+91 98765{i:05d}",
            customer_type=c_type,
            lifetime_value=ltv,
            previous_success_rate=prev_rate,
            total_payments=total_p,
            successful_payments=succ_p,
            opted_out=(i == 17),  # One customer opted out
            created_at=datetime.utcnow() - timedelta(days=random.randint(30, 365))
        )
        db.add(customer)
        customers.append(customer)

    db.commit()

    # 3. Create exactly 100 Payments & 100 Recovery Cases (2 per customer)
    payment_id_counter = 1001
    case_id_counter = 1001

    amounts_pool = [1499.0, 2999.0, 4999.0, 7999.0, 14999.0, 24999.0, 49999.0]

    for i, cust in enumerate(customers):
        for _ in range(2):  # Exactly 2 cases per customer = 100 cases
            amt = random.choice(amounts_pool)
            reason = random.choice(FAILURE_REASONS)
            p_method = random.choice(PAYMENT_METHODS)
            pid = f"PAY_{payment_id_counter}"
            payment_id_counter += 1

            p_date = datetime.utcnow() - timedelta(days=random.randint(1, 14))

            # Determine status distribution for 100 cases:
            # 40 OPEN, 35 RECOVERED, 15 ESCALATED, 10 STOPPED
            case_index = len(cases)
            if case_index < 40:
                c_status = "OPEN"
                p_status = "FAILED"
                p_retry = random.randint(0, 1)
            elif case_index < 75:
                c_status = "RECOVERED"
                p_status = "SUCCESS"
                p_retry = random.randint(1, 2)
            elif case_index < 90:
                c_status = "ESCALATED"
                p_status = "FAILED"
                p_retry = 3
            else:
                c_status = "STOPPED"
                p_status = "FAILED"
                p_retry = random.randint(1, 3)

            pmt = Payment(
                payment_id=pid,
                customer_id=cust.customer_id,
                amount=amt,
                currency="INR",
                payment_method=p_method,
                payment_date=p_date,
                status=p_status,
                failure_reason=reason,
                retry_count=p_retry,
                days_overdue=(datetime.utcnow() - p_date).days,
                created_at=p_date
            )
            db.add(pmt)
            db.flush()

            # Assign risk level based on amount and customer history
            if amt >= 20000 or cust.previous_success_rate < 0.75:
                risk = "HIGH"
                prob = round(random.uniform(0.40, 0.65), 2)
            elif amt >= 5000:
                risk = "MEDIUM"
                prob = round(random.uniform(0.66, 0.85), 2)
            else:
                risk = "LOW"
                prob = round(random.uniform(0.86, 0.97), 2)

            exp_val = round(amt * prob, 2)
            case_code = f"RR-{case_id_counter}"
            case_id_counter += 1

            diagnosis_map = {
                "INSUFFICIENT_FUNDS": "Insufficient account balance at gateway authorization.",
                "CARD_EXPIRED": "Card expiration date passed; update payment method required.",
                "NETWORK_ERROR": "Temporary bank connection failure during token exchange.",
                "BANK_DECLINED": "Issuing bank declined transaction check.",
                "MANDATE_FAILURE": "E-mandate auto-debit authentication failed.",
                "CHECKOUT_ABANDONMENT": "User abandoned payment OTP verification flow."
            }

            rec_map = {
                "INSUFFICIENT_FUNDS": "RETRY_PAYMENT",
                "CARD_EXPIRED": "REQUEST_CARD_UPDATE",
                "NETWORK_ERROR": "RETRY_PAYMENT",
                "BANK_DECLINED": "SEND_WHATSAPP",
                "MANDATE_FAILURE": "SEND_SMS",
                "CHECKOUT_ABANDONMENT": "SEND_EMAIL"
            }

            case = RecoveryCase(
                case_id=case_code,
                customer_id=cust.customer_id,
                payment_id=pmt.id,
                amount_at_risk=amt,
                status=c_status,
                risk_level=risk,
                recovery_probability=prob,
                expected_recovery_value=exp_val,
                attempts=p_retry,
                contact_attempts=1 if c_status in {"RECOVERED", "ESCALATED"} else 0,
                diagnosis=diagnosis_map[reason],
                recommended_action=rec_map[reason],
                current_action=rec_map[reason],
                created_at=p_date,
                resolved_at=datetime.utcnow() if c_status == "RECOVERED" else None
            )
            db.add(case)
            cases.append(case)

            # Audit log for creation
            log_det = AuditLog(
                case_id=case_code,
                agent_name="DetectionAgent",
                event="REVENUE_AT_RISK_DETECTED",
                decision="CASE_CREATED",
                reason=f"Failed payment detected for ₹{amt:,.2f} ({reason}). Risk: {risk}.",
                timestamp=p_date
            )
            db.add(log_det)

            if c_status == "RECOVERED":
                log_rec = AuditLog(
                    case_id=case_code,
                    agent_name="PaymentSimulator",
                    event="ACTION_EXECUTED",
                    decision="SUCCESS",
                    reason=f"₹{amt:,.2f} successfully recovered on retry attempt {p_retry}.",
                    timestamp=p_date + timedelta(hours=2)
                )
                db.add(log_rec)

                rec_act = RecoveryAction(
                    case_id=case_code,
                    action_type="RETRY_PAYMENT",
                    channel="GATEWAY",
                    action_status="EXECUTED",
                    reason="Gateway payment retry succeeded.",
                    executed_at=p_date + timedelta(hours=2),
                    result="SUCCESS"
                )
                db.add(rec_act)

            elif c_status == "ESCALATED":
                log_esc = AuditLog(
                    case_id=case_code,
                    agent_name="PolicyEngine",
                    event="POLICY_CHECK_REJECTED",
                    decision="ESCALATE_HUMAN",
                    reason="Max payment retry limit (3/3) reached. Escalated to human operator.",
                    timestamp=p_date + timedelta(days=1)
                )
                db.add(log_esc)

    db.commit()

    return {
        "customers": len(customers),
        "payments": payment_id_counter - 1001,
        "recovery_cases": len(cases)
    }
