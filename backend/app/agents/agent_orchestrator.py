"""
Central Agent Orchestrator for REVIVE AI.
Manages the recovery state machine, policy evaluation, action execution,
observation loops, idempotency, and audit logging.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models.recovery_case import RecoveryCase
from app.models.payment import Payment
from app.models.customer import Customer
from app.models.recovery_action import RecoveryAction
from app.models.promise_to_pay import PromiseToPay
from app.agents.detection_agent import DetectionAgent
from app.agents.diagnosis_agent import DiagnosisAgent
from app.agents.recovery_agent import RecoveryAgent, AllowedAction
from app.agents.escalation_agent import EscalationAgent
from app.policies.recovery_policy import RecoveryPolicy
from app.services.payment_simulator import PaymentSimulator
from app.services.notification_service import NotificationService
from app.services.audit_service import AuditService


class AgentOrchestrator:
    """
    Central workflow engine managing recovery case execution.
    Implements a robust state machine:
    DETECTED -> DIAGNOSED -> DECISION_MADE -> POLICY_CHECKED -> ACTION_EXECUTED -> OBSERVED -> RECOVERED/ESCALATED/STOPPED
    """

    @classmethod
    def run_recovery_case(
        cls,
        db: Session,
        case_id: str,
        seed: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Execute full recovery workflow loop for a single case until resolution,
        escalation, or policy stop.

        Args:
            db: Database session
            case_id: Recovery case ID
            seed: Optional random seed for reproducible testing

        Returns:
            Dictionary with case execution outcome summary
        """
        case = db.query(RecoveryCase).filter(RecoveryCase.case_id == case_id).first()
        if not case:
            raise ValueError(f"Recovery case '{case_id}' not found.")

        # Idempotency check: Already resolved or stopped
        if case.status in {"RECOVERED", "STOPPED", "ESCALATED"}:
            return {
                "case_id": case.case_id,
                "previous_status": case.status,
                "final_status": case.status,
                "action_taken": "NONE",
                "message": f"Case is already in terminal state '{case.status}'. No action taken.",
                "amount_recovered": case.amount_at_risk if case.status == "RECOVERED" else 0.0,
                "next_action": "STOP",
            }

        initial_status = case.status
        actions_taken = []
        final_action_name = "NONE"

        # Loop until terminal state or max iterations per run
        max_loop_steps = 5
        step_count = 0

        while case.status not in {"RECOVERED", "STOPPED", "ESCALATED"} and step_count < max_loop_steps:
            step_count += 1
            step_result = cls.run_single_step(db, case_id=case.case_id, seed=seed)
            final_action_name = step_result.get("action_taken", "NONE")
            actions_taken.append(final_action_name)

            if step_result.get("next_action") == "STOP" or case.status in {"RECOVERED", "STOPPED", "ESCALATED"}:
                break

        return {
            "case_id": case.case_id,
            "previous_status": initial_status,
            "final_status": case.status,
            "action_taken": final_action_name,
            "actions_executed": actions_taken,
            "amount_recovered": case.amount_at_risk if case.status == "RECOVERED" else 0.0,
            "next_action": "STOP" if case.status in {"RECOVERED", "STOPPED", "ESCALATED"} else "NEXT_STEP",
        }

    @classmethod
    def run_single_step(
        cls,
        db: Session,
        case_id: str,
        seed: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Execute exactly one bounded action step in the recovery workflow.

        Args:
            db: Database session
            case_id: Recovery case ID
            seed: Optional random seed for payment simulator

        Returns:
            Dictionary with step execution result
        """
        # 1. Load case, payment, and customer
        case = db.query(RecoveryCase).filter(RecoveryCase.case_id == case_id).first()
        if not case:
            raise ValueError(f"Recovery case '{case_id}' not found.")

        payment = db.query(Payment).filter(Payment.id == case.payment_id).first()
        if not payment:
            raise ValueError(f"Associated payment ID {case.payment_id} not found.")

        customer = db.query(Customer).filter(Customer.customer_id == payment.customer_id).first()
        if not customer:
            raise ValueError(f"Customer {payment.customer_id} not found.")

        # Idempotency check
        if case.status in {"RECOVERED", "STOPPED", "ESCALATED"}:
            return {
                "case_id": case.case_id,
                "status": case.status,
                "action_taken": "NONE",
                "message": f"Case already in '{case.status}' state.",
                "next_action": "STOP",
            }

        # STAGE 1: DETECTION & AUDIT LOG
        detection = DetectionAgent.detect_revenue_at_risk(payment, customer)
        if not detection["eligible"]:
            case.status = "STOPPED"
            db.commit()
            AuditService.log_event(
                db, case.case_id, "DETECTION_CHECK", "STOP",
                agent_name="DetectionAgent", reason=detection["reason"]
            )
            return {
                "case_id": case.case_id,
                "status": "STOPPED",
                "action_taken": "STOP",
                "message": detection["reason"],
                "next_action": "STOP",
            }

        # STAGE 2: FAILURE DIAGNOSIS
        diagnosis_res = DiagnosisAgent.diagnose_failure(payment, customer)
        case.diagnosis = diagnosis_res.diagnosis
        AuditService.log_event(
            db, case.case_id, "DIAGNOSIS_COMPLETED", diagnosis_res.recommended_action,
            agent_name="DiagnosisAgent", reason=f"{diagnosis_res.diagnosis} ({diagnosis_res.explanation})"
        )

        # STAGE 3: RECOVERY DECISION (LLM or Rule Engine)
        decision = RecoveryAgent.recommend_action(case, payment, customer)
        case.recommended_action = decision.action.value
        AuditService.log_event(
            db, case.case_id, "RECOVERY_DECISION", decision.action.value,
            agent_name="RecoveryAgent", reason=f"Recommendation: {decision.action.value}. Rationale: {decision.reason}"
        )

        # STAGE 4: POLICY ENGINE CHECK
        policy_eval = RecoveryPolicy.evaluate_proposed_action(
            case=case,
            payment=payment,
            customer=customer,
            proposed_action=decision.action.value
        )

        final_action = policy_eval["action"]
        case.current_action = final_action

        if policy_eval["overridden"]:
            AuditService.log_event(
                db, case.case_id, "POLICY_CHECK_REJECTED", final_action,
                agent_name="PolicyEngine",
                reason=f"LLM proposed '{decision.action.value}' REJECTED by Policy Engine. Overridden to '{final_action}'. Reason: {policy_eval['reason']}"
            )
        else:
            AuditService.log_event(
                db, case.case_id, "POLICY_CHECK_APPROVED", final_action,
                agent_name="PolicyEngine", reason=policy_eval["reason"]
            )

        # STAGE 5: ACTION EXECUTION & OBSERVATION LOOP
        execution_outcome = cls._execute_approved_action(
            db=db,
            case=case,
            payment=payment,
            customer=customer,
            action=final_action,
            seed=seed
        )

        # STAGE 6: STATE UPDATE & DB COMMIT
        db.commit()
        db.refresh(case)

        return {
            "case_id": case.case_id,
            "status": case.status,
            "action_taken": final_action,
            "policy_approved": not policy_eval["overridden"],
            "result": execution_outcome.get("result", "COMPLETED"),
            "amount_recovered": case.amount_at_risk if case.status == "RECOVERED" else 0.0,
            "next_action": "STOP" if case.status in {"RECOVERED", "STOPPED", "ESCALATED"} else "NEXT_STEP",
        }

    @classmethod
    def _execute_approved_action(
        cls,
        db: Session,
        case: RecoveryCase,
        payment: Payment,
        customer: Customer,
        action: str,
        seed: Optional[int] = None
    ) -> Dict[str, Any]:
        """Execute approved recovery action and update case/payment states."""

        # 1. RETRY_PAYMENT
        if action == "RETRY_PAYMENT":
            payment.retry_count += 1
            case.attempts += 1

            sim_res = PaymentSimulator.simulate_retry(
                payment=payment,
                recovery_probability=case.recovery_probability,
                seed=seed
            )

            # Record RecoveryAction
            rec_action = RecoveryAction(
                case_id=case.case_id,
                action_type="RETRY_PAYMENT",
                channel="GATEWAY",
                action_status="EXECUTED" if sim_res["status"] == "SUCCESS" else "FAILED",
                reason=sim_res["message"],
                executed_at=datetime.utcnow(),
                result=sim_res["status"],
            )
            db.add(rec_action)

            AuditService.log_event(
                db, case.case_id, "ACTION_EXECUTED", sim_res["status"],
                agent_name="PaymentSimulator", reason=sim_res["message"]
            )

            if sim_res["status"] == "SUCCESS":
                payment.status = "SUCCESS"
                case.status = "RECOVERED"
                case.resolved_at = datetime.utcnow()

                # Update customer stats
                customer.successful_payments += 1
                if customer.total_payments > 0:
                    customer.previous_success_rate = round(customer.successful_payments / customer.total_payments, 4)

                AuditService.log_event(
                    db, case.case_id, "WORKFLOW_STOPPED", "RECOVERED",
                    agent_name="AgentOrchestrator", reason=f"₹{payment.amount:,.2f} successfully recovered."
                )
            else:
                # Check if retry limit reached after failure
                if payment.retry_count >= RecoveryPolicy.evaluate_proposed_action(case, payment, customer, "RETRY_PAYMENT")["allowed"]:
                    pass  # Next step policy check will escalate

            return {"result": sim_res["status"], "details": sim_res}

        # 2. COMMUNICATION ACTIONS (SEND_EMAIL, SEND_WHATSAPP, SEND_SMS, REQUEST_CARD_UPDATE)
        elif action in {"SEND_EMAIL", "SEND_WHATSAPP", "SEND_SMS", "REQUEST_CARD_UPDATE"}:
            case.contact_attempts = (case.contact_attempts or 0) + 1
            case.attempts += 1

            notif_res = NotificationService.simulate_send_notification(
                action_type=action,
                customer=customer,
                payment=payment
            )

            rec_action = RecoveryAction(
                case_id=case.case_id,
                action_type=action,
                channel=notif_res["channel"],
                action_status="EXECUTED",
                reason=f"Message ID: {notif_res['message_id']}",
                executed_at=datetime.utcnow(),
                result="SENT",
            )
            db.add(rec_action)

            AuditService.log_event(
                db, case.case_id, "ACTION_EXECUTED", "SENT",
                agent_name="NotificationService", reason=f"Simulated outreach via {notif_res['channel']} ({notif_res['message_id']})"
            )

            case.status = "IN_PROGRESS"
            return {"result": "SENT", "details": notif_res}

        # 3. CREATE_PROMISE_TO_PAY
        elif action == "CREATE_PROMISE_TO_PAY":
            promise = PromiseToPay(
                customer_id=customer.customer_id,
                case_id=case.case_id,
                amount=payment.amount,
                promised_date=datetime.utcnow() + timedelta(days=3),
                status="PENDING",
                created_at=datetime.utcnow(),
            )
            db.add(promise)
            case.status = "IN_PROGRESS"

            AuditService.log_event(
                db, case.case_id, "PROMISE_CREATED", "PENDING",
                agent_name="RecoveryAgent", reason=f"Promise-to-Pay created for ₹{payment.amount:,.2f}"
            )
            return {"result": "PROMISE_CREATED", "details": {"amount": payment.amount}}

        # 4. ESCALATE_HUMAN
        elif action == "ESCALATE_HUMAN":
            EscalationAgent.escalate_case(
                db=db,
                case=case,
                reason="Policy boundary reached or complex recovery requires manual review.",
                escalated_by="AgentOrchestrator"
            )
            return {"result": "ESCALATED"}

        # 5. STOP
        elif action == "STOP":
            case.status = "STOPPED"
            AuditService.log_event(
                db, case.case_id, "WORKFLOW_STOPPED", "STOPPED",
                agent_name="AgentOrchestrator", reason="Workflow stopped by policy or system directive."
            )
            return {"result": "STOPPED"}

        return {"result": "UNKNOWN_ACTION"}

    @classmethod
    def run_batch_recovery(
        cls,
        db: Session,
        limit: int = 100
    ) -> Dict[str, Any]:
        """
        Process batch of eligible open recovery cases (up to limit <= 500).

        Args:
            db: Database session
            limit: Maximum cases to process (max 500)

        Returns:
            Dictionary with batch execution summary metrics
        """
        safe_limit = min(500, max(1, limit))

        # Query eligible open/in-progress recovery cases
        cases = db.query(RecoveryCase).filter(
            RecoveryCase.status.in_(["OPEN", "IN_PROGRESS"])
        ).limit(safe_limit).all()

        if not cases:
            return {
                "cases_processed": 0,
                "recovered_cases": 0,
                "escalated_cases": 0,
                "stopped_cases": 0,
                "revenue_at_risk": 0.0,
                "recovered_revenue": 0.0,
                "recovery_rate": 0.0,
            }

        recovered_count = 0
        escalated_count = 0
        stopped_count = 0
        total_at_risk = 0.0
        total_recovered_revenue = 0.0

        for case in cases:
            total_at_risk += case.amount_at_risk
            res = cls.run_recovery_case(db, case_id=case.case_id)

            if case.status == "RECOVERED":
                recovered_count += 1
                total_recovered_revenue += case.amount_at_risk
            elif case.status == "ESCALATED":
                escalated_count += 1
            elif case.status == "STOPPED":
                stopped_count += 1

        recovery_rate = (total_recovered_revenue / total_at_risk) if total_at_risk > 0 else 0.0

        return {
            "cases_processed": len(cases),
            "recovered_cases": recovered_count,
            "escalated_cases": escalated_count,
            "stopped_cases": stopped_count,
            "revenue_at_risk": round(total_at_risk, 2),
            "recovered_revenue": round(total_recovered_revenue, 2),
            "recovery_rate": round(recovery_rate, 4),
        }
