export interface Customer {
  id: number;
  customer_id: string;
  name: string;
  email: string;
  phone?: string;
  customer_type: 'INDIVIDUAL' | 'BUSINESS';
  lifetime_value: number;
  previous_success_rate: number;
  total_payments: number;
  successful_payments: number;
  opted_out: boolean;
  created_at: string;
}

export interface Payment {
  id: number;
  payment_id: string;
  customer_id: string;
  amount: number;
  currency: string;
  payment_method: string;
  payment_date: string;
  status: 'PENDING' | 'SUCCESS' | 'FAILED';
  failure_reason: string;
  retry_count: number;
  days_overdue: number;
}

export interface RecoveryCase {
  id: number;
  case_id: string;
  payment_id: number;
  customer_id: string;
  amount_at_risk: number;
  recovery_probability: number;
  expected_recovery_value: number;
  risk_level: 'HIGH' | 'MEDIUM' | 'LOW';
  status: 'OPEN' | 'IN_PROGRESS' | 'RECOVERED' | 'ESCALATED' | 'STOPPED';
  attempts: number;
  contact_attempts: number;
  diagnosis?: string;
  recommended_action?: string;
  current_action?: string;
  created_at?: string;
  resolved_at?: string;

  // Nested details if returned by detailed view
  payment?: Payment;
  customer?: Customer;
}

export interface RecoveryCaseDetails {
  case_id: string;
  payment: Payment;
  customer: Customer;
  recovery: {
    amount_at_risk: number;
    recovery_probability: number;
    expected_recovery_value: number;
    risk_level: 'HIGH' | 'MEDIUM' | 'LOW';
    status: string;
    attempts: number;
    contact_attempts: number;
    diagnosis?: string;
    recommended_action?: string;
    current_action?: string;
  };
  created_at?: string;
  resolved_at?: string;
}

export interface RecoveryMetrics {
  total_revenue_at_risk: number;
  expected_recovery: number;
  actual_recovered_revenue: number;
  recovery_rate: number;
  active_cases: number;
  recovered_cases: number;
  escalated_cases: number;
  stopped_cases: number;
  total_actions: number;
  successful_actions: number;
  failed_actions: number;
}

export interface AgentStatus {
  agent: string;
  status: string;
  ai_mode: 'LLM' | 'FALLBACK';
  policy_engine: string;
  max_retry_attempts: number;
  max_contact_attempts: number;
  high_value_threshold: number;
}

export interface AgentActivity {
  id: number;
  case_id: string;
  agent?: string;
  action: string;
  result: string;
  reason?: string;
  timestamp: string;
}

export interface TimelineEvent {
  timestamp: string;
  stage: string;
  agent?: string;
  description: string;
}

export interface AuditLogItem {
  id: number;
  case_id: string;
  agent_name: string;
  event: string;
  decision: string;
  reason?: string;
  timestamp: string;
}

export interface CaseRunResponse {
  case_id: string;
  previous_status?: string;
  final_status: string;
  action_taken: string;
  actions_executed?: string[];
  amount_recovered: number;
  next_action: string;
  message?: string;
}

export interface BatchRunResponse {
  cases_processed: number;
  recovered_cases: number;
  escalated_cases: number;
  stopped_cases: number;
  revenue_at_risk: number;
  recovered_revenue: number;
  recovery_rate: number;
}

export interface ChartDataPoint {
  category: string;
  revenue_at_risk: number;
  expected_recovery: number;
  actual_recovered: number;
}

export interface ActionPerformance {
  action_type: string;
  label: string;
  total_attempts: number;
  successful_attempts: number;
  success_rate: number;
}

export interface ModelInfo {
  model_name: string;
  version: string;
  trained_at?: string;
  metrics: {
    accuracy: number;
    precision: number;
    recall: number;
    f1_score: number;
    roc_auc: number;
  };
}

export interface FeatureImportance {
  features: Array<{
    feature: string;
    importance: number;
  }>;
}
