"""
Recovery analysis service.
Orchestrates ML predictions and recovery case creation.
"""

from typing import Dict, Any
from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase
from app.models.customer import Customer
from app.ml.predict import RecoveryPredictor
from datetime import datetime, timedelta


class RecoveryAnalysisService:
    """
    Service layer for recovery analysis.
    Combines ML predictions with business logic.
    """
    
    @staticmethod
    def analyze_failed_payments(db: Session) -> Dict[str, Any]:
        """
        Analyze all failed payments and create/update recovery cases.
        
        Args:
            db: Database session
            
        Returns:
            Dictionary with analysis summary
        """
        # Get predictions for failed payments
        predictions = RecoveryPredictor.predict_batch_payments(db)
        
        if not predictions:
            return {
                'payments_analyzed': 0,
                'recovery_cases_created': 0,
                'high_risk_cases': 0,
                'medium_risk_cases': 0,
                'low_risk_cases': 0,
                'revenue_at_risk': 0.0,
                'expected_recovery': 0.0,
            }
        
        created_count = 0
        high_risk = 0
        medium_risk = 0
        low_risk = 0
        total_revenue_at_risk = 0.0
        total_expected_recovery = 0.0
        
        for pred in predictions:
            payment_id = pred['payment_id']
            
            # Get payment and customer
            payment = db.query(Payment).filter(
                Payment.payment_id == payment_id
            ).first()
            
            if not payment:
                continue
            
            customer = db.query(Customer).filter(
                Customer.customer_id == payment.customer_id
            ).first()
            
            if not customer or customer.opted_out:
                continue
            
            # Check if recovery case already exists
            existing_case = db.query(RecoveryCase).filter(
                RecoveryCase.payment_id == payment.id
            ).first()
            
            if existing_case:
                continue  # Already has a case
            
            # Create recovery case
            risk_level = pred['risk_level']
            recovery_prob = pred['recovery_probability']
            expected_value = pred['expected_recovery_value']
            
            case_id = f"CASE_{datetime.utcnow().strftime('%Y%m%d')}_{payment.id}_{hash(payment_id) % 100000}"
            
            recovery_case = RecoveryCase(
                case_id=case_id,
                payment_id=payment.id,
                customer_id=payment.customer_id,
                amount_at_risk=payment.amount,
                recovery_probability=recovery_prob,
                expected_recovery_value=expected_value,
                risk_level=risk_level,
                diagnosis=None,
                recommended_action=None,
                current_action=None,
                status="OPEN",
                created_at=datetime.utcnow(),
                next_action_at=datetime.utcnow() + timedelta(hours=1),
            )
            
            db.add(recovery_case)
            created_count += 1
            
            # Track metrics
            total_revenue_at_risk += payment.amount
            total_expected_recovery += expected_value
            
            if risk_level == 'HIGH':
                high_risk += 1
            elif risk_level == 'MEDIUM':
                medium_risk += 1
            else:
                low_risk += 1
        
        # Commit all at once
        try:
            db.commit()
        except Exception as e:
            db.rollback()
            raise e
        
        return {
            'payments_analyzed': len(predictions),
            'recovery_cases_created': created_count,
            'high_risk_cases': high_risk,
            'medium_risk_cases': medium_risk,
            'low_risk_cases': low_risk,
            'revenue_at_risk': round(total_revenue_at_risk, 2),
            'expected_recovery': round(total_expected_recovery, 2),
        }
    
    @staticmethod
    def get_revenue_summary(db: Session) -> Dict[str, Any]:
        """
        Get revenue summary from recovery cases.
        
        Args:
            db: Database session
            
        Returns:
            Dictionary with revenue metrics
        """
        # Query recovery cases by status and risk level
        cases = db.query(RecoveryCase).filter(
            RecoveryCase.status.in_(['OPEN', 'IN_PROGRESS'])
        ).all()
        
        if not cases:
            return {
                'total_revenue_at_risk': 0.0,
                'expected_recovery': 0.0,
                'high_risk_revenue': 0.0,
                'medium_risk_revenue': 0.0,
                'low_risk_revenue': 0.0,
                'number_of_cases': 0,
                'cases_by_risk': {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0},
            }
        
        total_at_risk = 0.0
        total_expected = 0.0
        high_revenue = 0.0
        medium_revenue = 0.0
        low_revenue = 0.0
        risk_counts = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        
        for case in cases:
            total_at_risk += case.amount_at_risk
            total_expected += case.expected_recovery_value
            
            if case.risk_level == 'HIGH':
                high_revenue += case.expected_recovery_value
                risk_counts['HIGH'] += 1
            elif case.risk_level == 'MEDIUM':
                medium_revenue += case.expected_recovery_value
                risk_counts['MEDIUM'] += 1
            else:
                low_revenue += case.expected_recovery_value
                risk_counts['LOW'] += 1
        
        return {
            'total_revenue_at_risk': round(total_at_risk, 2),
            'expected_recovery': round(total_expected, 2),
            'high_risk_revenue': round(high_revenue, 2),
            'medium_risk_revenue': round(medium_revenue, 2),
            'low_risk_revenue': round(low_revenue, 2),
            'number_of_cases': len(cases),
            'cases_by_risk': risk_counts,
        }
    
    @staticmethod
    def get_recovery_opportunities(
        db: Session,
        risk_level: str = None,
        status: str = None,
        min_amount: float = None,
        max_amount: float = None,
        limit: int = 100,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Get recovery opportunities sorted by expected recovery value.
        
        Args:
            db: Database session
            risk_level: Filter by risk level (HIGH, MEDIUM, LOW)
            status: Filter by status
            min_amount: Minimum amount at risk
            max_amount: Maximum amount at risk
            limit: Maximum results
            offset: Result offset for pagination
            
        Returns:
            Dictionary with cases and pagination info
        """
        query = db.query(RecoveryCase)
        
        if status and status != 'ALL':
            query = query.filter(RecoveryCase.status == status)

        if risk_level and risk_level != 'ALL':
            query = query.filter(RecoveryCase.risk_level == risk_level)
        
        if min_amount:
            query = query.filter(RecoveryCase.amount_at_risk >= min_amount)
        
        if max_amount:
            query = query.filter(RecoveryCase.amount_at_risk <= max_amount)
        
        # Order by expected recovery value (descending)
        query = query.order_by(RecoveryCase.expected_recovery_value.desc())
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        cases = query.offset(offset).limit(limit).all()
        
        # Format response
        opportunities = []
        for case in cases:
            opportunities.append({
                'case_id': case.case_id,
                'payment_id': db.query(Payment).filter(
                    Payment.id == case.payment_id
                ).first().payment_id,
                'customer_id': case.customer_id,
                'amount_at_risk': case.amount_at_risk,
                'recovery_probability': case.recovery_probability,
                'expected_recovery_value': case.expected_recovery_value,
                'risk_level': case.risk_level,
                'status': case.status,
                'created_at': case.created_at.isoformat() if case.created_at else None,
            })
        
        return {
            'opportunities': opportunities,
            'total': total,
            'limit': limit,
            'offset': offset,
            'pages': (total + limit - 1) // limit,
        }
    
    @staticmethod
    def get_case_details(db: Session, case_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a recovery case.
        
        Args:
            db: Database session
            case_id: Case ID
            
        Returns:
            Dictionary with case details
        """
        case = db.query(RecoveryCase).filter(
            RecoveryCase.case_id == case_id
        ).first()
        
        if not case:
            raise ValueError(f"Case {case_id} not found")
        
        payment = db.query(Payment).filter(
            Payment.id == case.payment_id
        ).first()
        
        customer = db.query(Customer).filter(
            Customer.customer_id == case.customer_id
        ).first()
        
        return {
            'case_id': case.case_id,
            'payment': {
                'payment_id': payment.payment_id,
                'amount': payment.amount,
                'status': payment.status,
                'failure_reason': payment.failure_reason,
                'payment_method': payment.payment_method,
                'retry_count': payment.retry_count,
                'days_overdue': payment.days_overdue,
            },
            'customer': {
                'customer_id': customer.customer_id,
                'name': customer.name,
                'email': customer.email,
                'lifetime_value': customer.lifetime_value,
                'previous_success_rate': customer.previous_success_rate,
                'opted_out': customer.opted_out,
            },
            'recovery': {
                'amount_at_risk': case.amount_at_risk,
                'recovery_probability': case.recovery_probability,
                'expected_recovery_value': case.expected_recovery_value,
                'risk_level': case.risk_level,
                'status': case.status,
                'attempts': case.attempts,
                'contact_attempts': case.contact_attempts,
                'diagnosis': case.diagnosis,
                'recommended_action': case.recommended_action,
                'current_action': case.current_action,
            },
            'created_at': case.created_at.isoformat() if case.created_at else None,
            'resolved_at': case.resolved_at.isoformat() if case.resolved_at else None,
        }

    @staticmethod
    def get_recovery_metrics(db: Session) -> Dict[str, Any]:
        """
        Get comprehensive recovery performance metrics including actual recovered revenue.

        Args:
            db: Database session

        Returns:
            Dictionary of metrics
        """
        from app.models.recovery_action import RecoveryAction

        cases = db.query(RecoveryCase).all()

        total_at_risk = sum(c.amount_at_risk for c in cases)
        expected_rec = sum(c.expected_recovery_value for c in cases)

        recovered_cases = [c for c in cases if c.status == "RECOVERED"]
        actual_recovered_revenue = sum(c.amount_at_risk for c in recovered_cases)

        active_cases_count = len([c for c in cases if c.status in ("OPEN", "IN_PROGRESS")])
        escalated_cases_count = len([c for c in cases if c.status == "ESCALATED"])
        stopped_cases_count = len([c for c in cases if c.status == "STOPPED"])

        recovery_rate = (actual_recovered_revenue / total_at_risk) if total_at_risk > 0 else 0.0

        # Actions statistics
        actions = db.query(RecoveryAction).all()
        total_actions = len(actions)
        successful_actions = len([a for a in actions if a.action_status in ("EXECUTED", "SENT") and a.result in ("SUCCESS", "SENT")])
        failed_actions = len([a for a in actions if a.action_status == "FAILED" or a.result == "FAILED"])

        return {
            "total_revenue_at_risk": round(total_at_risk, 2),
            "expected_recovery": round(expected_rec, 2),
            "actual_recovered_revenue": round(actual_recovered_revenue, 2),
            "recovery_rate": round(recovery_rate, 4),
            "active_cases": active_cases_count,
            "recovered_cases": len(recovered_cases),
            "escalated_cases": escalated_cases_count,
            "stopped_cases": stopped_cases_count,
            "total_actions": total_actions,
            "successful_actions": successful_actions,
            "failed_actions": failed_actions,
        }

    @staticmethod
    def get_performance_chart_data(db: Session) -> List[Dict[str, Any]]:
        """
        Aggregate revenue performance metrics grouped by risk tier for comparison charts.
        """
        cases = db.query(RecoveryCase).all()
        risk_tiers = ["HIGH", "MEDIUM", "LOW"]
        chart_data = []

        for tier in risk_tiers:
            tier_cases = [c for c in cases if c.risk_level == tier]
            at_risk = sum(c.amount_at_risk for c in tier_cases)
            expected = sum(c.expected_recovery_value for c in tier_cases)
            recovered = sum(c.amount_at_risk for c in tier_cases if c.status == "RECOVERED")

            chart_data.append({
                "category": f"{tier} RISK",
                "revenue_at_risk": round(at_risk, 2),
                "expected_recovery": round(expected, 2),
                "actual_recovered": round(recovered, 2),
            })

        return chart_data

    @staticmethod
    def get_action_performance_data(db: Session) -> List[Dict[str, Any]]:
        """
        Aggregate action performance success rates per action_type from database.
        """
        from app.models.recovery_action import RecoveryAction

        actions = db.query(RecoveryAction).all()
        action_types = ["RETRY_PAYMENT", "SEND_EMAIL", "SEND_WHATSAPP", "SEND_SMS", "REQUEST_CARD_UPDATE"]
        result_list = []

        for atype in action_types:
            type_actions = [a for a in actions if a.action_type == atype]
            total = len(type_actions)
            successful = len([a for a in type_actions if a.action_status in ("EXECUTED", "SENT") and a.result in ("SUCCESS", "SENT")])
            rate = round((successful / total * 100), 1) if total > 0 else 0.0

            result_list.append({
                "action_type": atype,
                "label": atype.replace("_", " ").title(),
                "total_attempts": total,
                "successful_attempts": successful,
                "success_rate": rate,
            })

        return result_list
