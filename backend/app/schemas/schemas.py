"""
Pydantic schemas for API requests and responses.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ==================== Customer Schemas ====================

class CustomerBase(BaseModel):
    """Base customer schema."""
    customer_id: str
    name: str
    email: str
    phone: Optional[str] = None
    customer_type: str
    lifetime_value: float
    previous_success_rate: float
    total_payments: int
    successful_payments: int
    opted_out: bool = False


class CustomerCreate(CustomerBase):
    """Schema for creating a new customer."""
    pass


class CustomerResponse(CustomerBase):
    """Schema for customer API responses."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Payment Schemas ====================

class PaymentBase(BaseModel):
    """Base payment schema."""
    payment_id: str
    customer_id: str
    amount: float
    currency: str
    payment_method: str
    payment_date: datetime
    status: str
    failure_reason: str = "NONE"
    retry_count: int = 0
    subscription_id: Optional[str] = None
    days_overdue: int = 0


class PaymentCreate(PaymentBase):
    """Schema for creating a new payment."""
    pass


class PaymentResponse(PaymentBase):
    """Schema for payment API responses."""
    id: int
    created_at: datetime
    customer: Optional[CustomerResponse] = None
    
    class Config:
        from_attributes = True


# ==================== Recovery Case Schemas ====================

class RecoveryCaseBase(BaseModel):
    """Base recovery case schema."""
    case_id: str
    payment_id: int
    customer_id: str
    amount_at_risk: float
    recovery_probability: float
    expected_recovery_value: float
    risk_level: str
    diagnosis: Optional[str] = None
    recommended_action: Optional[str] = None
    current_action: Optional[str] = None
    status: str
    attempts: int = 0
    contact_attempts: int = 0
    next_action_at: Optional[datetime] = None


class RecoveryCaseCreate(RecoveryCaseBase):
    """Schema for creating a new recovery case."""
    pass


class RecoveryCaseResponse(RecoveryCaseBase):
    """Schema for recovery case API responses."""
    id: int
    created_at: datetime
    resolved_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ==================== Recovery Action Schemas ====================

class RecoveryActionBase(BaseModel):
    """Base recovery action schema."""
    case_id: str
    action_type: str
    channel: Optional[str] = None
    action_status: str
    reason: Optional[str] = None
    executed_at: Optional[datetime] = None
    result: Optional[str] = None


class RecoveryActionCreate(RecoveryActionBase):
    """Schema for creating a new recovery action."""
    pass


class RecoveryActionResponse(RecoveryActionBase):
    """Schema for recovery action API responses."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Audit Log Schemas ====================

class AuditLogBase(BaseModel):
    """Base audit log schema."""
    case_id: str
    agent_name: Optional[str] = None
    event: str
    decision: str
    reason: Optional[str] = None


class AuditLogCreate(AuditLogBase):
    """Schema for creating a new audit log."""
    pass


class AuditLogResponse(AuditLogBase):
    """Schema for audit log API responses."""
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True


# ==================== Promise to Pay Schemas ====================

class PromiseToPayBase(BaseModel):
    """Base promise to pay schema."""
    customer_id: str
    case_id: str
    amount: float
    promised_date: datetime
    status: str = "PENDING"


class PromiseToPayCreate(PromiseToPayBase):
    """Schema for creating a new promise to pay."""
    pass


class PromiseToPayResponse(PromiseToPayBase):
    """Schema for promise to pay API responses."""
    id: int
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ==================== Pagination Schemas ====================

class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class PaginatedResponse(BaseModel):
    """Generic paginated response."""
    items: List
    page: int
    page_size: int
    total: int
    pages: int


class PaginatedCustomerResponse(PaginatedResponse):
    """Paginated customer response."""
    items: List[CustomerResponse]


class PaginatedPaymentResponse(PaginatedResponse):
    """Paginated payment response."""
    items: List[PaymentResponse]


# ==================== Health Check Schema ====================

class HealthResponse(BaseModel):
    """Health check response schema."""
    status: str
    service: str
    database: str


# ==================== Phase 2: ML and Recovery Analysis Schemas ====================

class MLModelInfoResponse(BaseModel):
    """ML model information response."""
    model: str = "RandomForestClassifier"
    version: str
    training_records: Optional[int] = None
    test_records: Optional[int] = None
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    roc_auc: Optional[float] = None
    saved_at: Optional[str] = None
    error: Optional[str] = None


class FeatureImportanceItem(BaseModel):
    """Feature importance item."""
    feature: str
    importance: float


class FeatureImportanceResponse(BaseModel):
    """Feature importance response."""
    features: List[FeatureImportanceItem]
    total_features: int


class PredictionRequest(BaseModel):
    """Request schema for single payment prediction."""
    payment_id: str


class PredictionResponse(BaseModel):
    """Response schema for single payment prediction."""
    payment_id: str
    amount_at_risk: float
    recovery_probability: float
    expected_recovery_value: float
    risk_level: str
    predicted_class: int
    error: Optional[str] = None


class BatchPredictionResponse(BaseModel):
    """Response schema for batch predictions."""
    predictions: List[PredictionResponse]
    total: int


class RecoveryOpportunityItem(BaseModel):
    """Single recovery opportunity in list."""
    case_id: str
    payment_id: str
    customer_id: str
    amount_at_risk: float
    recovery_probability: float
    expected_recovery_value: float
    risk_level: str
    status: str
    created_at: Optional[str] = None


class RecoveryOpportunitiesResponse(BaseModel):
    """Recovery opportunities list response."""
    opportunities: List[RecoveryOpportunityItem]
    total: int
    limit: int
    offset: int
    pages: int


class RecoveryAnalysisSummary(BaseModel):
    """Summary of recovery analysis."""
    payments_analyzed: int
    recovery_cases_created: int
    high_risk_cases: int
    medium_risk_cases: int
    low_risk_cases: int
    revenue_at_risk: float
    expected_recovery: float


class RevenueSummaryResponse(BaseModel):
    """Revenue summary response."""
    total_revenue_at_risk: float
    expected_recovery: float
    high_risk_revenue: float
    medium_risk_revenue: float
    low_risk_revenue: float
    number_of_cases: int
    cases_by_risk: dict


class PaymentDetail(BaseModel):
    """Payment details in case."""
    payment_id: str
    amount: float
    status: str
    failure_reason: str
    payment_method: str
    retry_count: int
    days_overdue: int


class CustomerDetail(BaseModel):
    """Customer details in case."""
    customer_id: str
    name: str
    email: str
    lifetime_value: float
    previous_success_rate: float
    opted_out: bool


class RecoveryDetail(BaseModel):
    """Recovery details in case."""
    amount_at_risk: float
    recovery_probability: float
    expected_recovery_value: float
    risk_level: str
    status: str
    attempts: int
    contact_attempts: int
    diagnosis: Optional[str] = None
    recommended_action: Optional[str] = None
    current_action: Optional[str] = None


class RecoveryCaseDetailsResponse(BaseModel):
    """Detailed recovery case response."""
    case_id: str
    payment: PaymentDetail
    customer: CustomerDetail
    recovery: RecoveryDetail
    created_at: Optional[str] = None
    resolved_at: Optional[str] = None


# ==================== Phase 3: Agent and Recovery Metrics Schemas ====================

class AgentStatusResponse(BaseModel):
    """Agent status response."""
    agent: str = "REVIVE Recovery Agent"
    status: str = "READY"
    ai_mode: str  # LLM or FALLBACK
    policy_engine: str = "ACTIVE"
    max_retry_attempts: int
    max_contact_attempts: int
    high_value_threshold: float


class AgentActivityItem(BaseModel):
    """Agent activity event item."""
    id: int
    case_id: str
    agent: Optional[str] = None
    action: str
    result: str
    reason: Optional[str] = None
    timestamp: str


class TimelineEventItem(BaseModel):
    """Simplified timeline event item for case history."""
    timestamp: str
    stage: str
    agent: Optional[str] = None
    description: str


class CaseRunResponse(BaseModel):
    """Response schema for running a recovery case."""
    case_id: str
    previous_status: Optional[str] = None
    final_status: str
    action_taken: str
    actions_executed: Optional[List[str]] = None
    amount_recovered: float = 0.0
    next_action: str = "STOP"
    message: Optional[str] = None


class BatchRunRequest(BaseModel):
    """Batch recovery request."""
    limit: int = Field(default=100, ge=1, le=500)


class BatchRunResponse(BaseModel):
    """Batch recovery response metrics."""
    cases_processed: int
    recovered_cases: int
    escalated_cases: int
    stopped_cases: int
    revenue_at_risk: float
    recovered_revenue: float
    recovery_rate: float


class RecoveryMetricsResponse(BaseModel):
    """Comprehensive recovery performance metrics."""
    total_revenue_at_risk: float
    expected_recovery: float
    actual_recovered_revenue: float
    recovery_rate: float
    active_cases: int
    recovered_cases: int
    escalated_cases: int
    stopped_cases: int
    total_actions: int
    successful_actions: int
    failed_actions: int


class EscalationRequest(BaseModel):
    """Manual or triggered escalation request."""
    reason: Optional[str] = "Manual escalation requested."

