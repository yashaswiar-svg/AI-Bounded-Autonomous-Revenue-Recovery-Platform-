import React, { useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { PageContainer } from '../components/layout/PageContainer';
import { DiagnosisCard } from '../components/recovery/DiagnosisCard';
import { DecisionCard } from '../components/recovery/DecisionCard';
import { PolicyCard } from '../components/recovery/PolicyCard';
import { ActionResultModal } from '../components/recovery/ActionResultModal';
import { RecoveryTimeline } from '../components/recovery/RecoveryTimeline';
import { AuditTrailTable } from '../components/recovery/AuditTrailTable';
import { RiskBadge } from '../components/recovery/RiskBadge';
import { StatusBadge } from '../components/recovery/StatusBadge';
import { LoadingState } from '../components/common/LoadingState';
import { ErrorState } from '../components/common/ErrorState';
import { Button } from '../components/common/Button';
import { useCaseDetails } from '../hooks/useRecovery';
import { recoveryApi } from '../api/recovery';
import { formatCurrency } from '../utils/currency';
import { formatActionName } from '../utils/status';
import { CaseRunResponse } from '../types';
import { ArrowLeft, Play, FastForward, AlertOctagon, Octagon, ShieldAlert } from 'lucide-react';

export const RecoveryCaseDetails: React.FC = () => {
  const { caseId } = useParams<{ caseId: string }>();
  const navigate = useNavigate();
  const { details, timeline, auditTrail, loading, error, refetch } = useCaseDetails(caseId);

  const [modalActionType, setModalActionType] = useState<'RUN' | 'NEXT' | 'ESCALATE' | 'STOP' | null>(null);
  const [actionLoading, setActionLoading] = useState<boolean>(false);
  const [actionResult, setActionResult] = useState<CaseRunResponse | null>(null);

  if (loading) {
    return <LoadingState message={`Loading details for case #${caseId}...`} />;
  }

  if (error || !details) {
    return (
      <PageContainer>
        <ErrorState
          title="Recovery case not found"
          message={error || `Case ID '${caseId}' does not exist.`}
          onRetry={() => navigate('/recovery')}
        />
      </PageContainer>
    );
  }

  const probPct = (details.recovery.recovery_probability * 100).toFixed(0);
  const recommendedAction = details.recovery.recommended_action || details.recovery.current_action || 'RETRY_PAYMENT';
  const isTerminal = ['RECOVERED', 'STOPPED'].includes(details.recovery.status);

  const handleExecuteAction = async () => {
    if (!caseId || !modalActionType) return;
    setActionLoading(true);
    try {
      let res: CaseRunResponse;
      if (modalActionType === 'RUN') {
        res = await recoveryApi.runCase(caseId);
      } else if (modalActionType === 'NEXT') {
        res = await recoveryApi.runNextAction(caseId);
      } else if (modalActionType === 'ESCALATE') {
        const esc = await recoveryApi.escalateCase(caseId, 'Manual escalation from case detail view.');
        res = {
          case_id: caseId,
          final_status: 'ESCALATED',
          action_taken: 'ESCALATE_HUMAN',
          amount_recovered: 0,
          next_action: 'STOP',
          message: esc.reason,
        };
      } else {
        const stp = await recoveryApi.stopCase(caseId);
        res = {
          case_id: caseId,
          final_status: 'STOPPED',
          action_taken: 'STOP',
          amount_recovered: 0,
          next_action: 'STOP',
          message: stp.message,
        };
      }
      setActionResult(res);
      refetch();
    } catch (err: any) {
      alert(err?.response?.data?.detail || err?.message || 'Action execution failed.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleModalClose = () => {
    setModalActionType(null);
    setActionResult(null);
  };

  return (
    <PageContainer>
      {/* Back Link */}
      <Link
        to="/recovery"
        className="inline-flex items-center text-xs font-semibold text-slate-500 hover:text-slate-900 transition-colors"
      >
        <ArrowLeft className="w-3.5 h-3.5 mr-1" /> Back to Recovery Opportunities
      </Link>

      {/* Case Header Card */}
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-2xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div>
            <div className="flex items-center space-x-2">
              <h2 className="text-xl font-bold text-slate-900 font-mono">#{details.case_id}</h2>
              <RiskBadge risk={details.recovery.risk_level} />
              <StatusBadge status={details.recovery.status} />
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Customer: <span className="font-bold text-slate-800">{details.customer.name}</span> ({details.customer.email})
            </p>
          </div>

          <div className="text-right">
            <span className="text-xs font-semibold text-slate-400 block uppercase">Revenue at Risk</span>
            <span className="text-2xl font-black text-slate-900 font-mono">
              {formatCurrency(details.recovery.amount_at_risk)}
            </span>
          </div>
        </div>

        {/* 4 Overview Metric Stats */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
            <span className="text-slate-400 block font-semibold text-[10px]">Recovery Probability</span>
            <span className="text-base font-bold text-sky-600">{probPct}%</span>
          </div>
          <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
            <span className="text-slate-400 block font-semibold text-[10px]">Expected Recovery Value</span>
            <span className="text-base font-bold text-emerald-600 font-mono">
              {formatCurrency(details.recovery.expected_recovery_value)}
            </span>
          </div>
          <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
            <span className="text-slate-400 block font-semibold text-[10px]">Payment Retry Count</span>
            <span className="text-base font-bold text-slate-900">{details.payment.retry_count} / 3</span>
          </div>
          <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
            <span className="text-slate-400 block font-semibold text-[10px]">Contact Attempts</span>
            <span className="text-base font-bold text-slate-900">{details.recovery.contact_attempts} / 2</span>
          </div>
        </div>

        {/* Action Controls Bar */}
        {!isTerminal && (
          <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-slate-100">
            <div className="flex items-center space-x-2">
              <Button
                variant="primary"
                onClick={() => setModalActionType('RUN')}
                icon={<Play className="w-4 h-4" />}
              >
                Execute {formatActionName(recommendedAction)}
              </Button>
              <Button
                variant="outline"
                onClick={() => setModalActionType('NEXT')}
                icon={<FastForward className="w-4 h-4" />}
              >
                Step Next Action
              </Button>
            </div>

            <div className="flex items-center space-x-2">
              <Button
                variant="outline"
                onClick={() => setModalActionType('ESCALATE')}
                icon={<AlertOctagon className="w-4 h-4 text-amber-600" />}
              >
                Escalate Human
              </Button>
              <Button
                variant="ghost"
                onClick={() => setModalActionType('STOP')}
                icon={<Octagon className="w-4 h-4 text-slate-400" />}
              >
                Stop Case
              </Button>
            </div>
          </div>
        )}
      </div>

      {/* AI Intelligence Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <DiagnosisCard details={details} />
        <DecisionCard details={details} />
      </div>

      {/* Policy Engine Card */}
      <PolicyCard details={details} />

      {/* Lifecycle Timeline & Audit Trail */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <RecoveryTimeline timeline={timeline} />
        </div>
        <div className="lg:col-span-2">
          <AuditTrailTable logs={auditTrail} />
        </div>
      </div>

      {/* Action Execution Result Modal */}
      <ActionResultModal
        isOpen={modalActionType !== null}
        onClose={handleModalClose}
        actionType={modalActionType}
        onConfirm={handleExecuteAction}
        loading={actionLoading}
        result={actionResult}
        details={details}
      />
    </PageContainer>
  );
};
