import React from 'react';
import { Modal } from '../common/Modal';
import { Button } from '../common/Button';
import { CaseRunResponse, RecoveryCaseDetails } from '../../types';
import { formatCurrency } from '../../utils/currency';
import { formatActionName } from '../../utils/status';
import { CheckCircle2, AlertOctagon, ShieldAlert, ArrowRight, XCircle } from 'lucide-react';

interface ActionResultModalProps {
  isOpen: boolean;
  onClose: () => void;
  actionType: 'RUN' | 'NEXT' | 'ESCALATE' | 'STOP' | null;
  onConfirm: () => void;
  loading: boolean;
  result: CaseRunResponse | null;
  details: RecoveryCaseDetails | null;
}

export const ActionResultModal: React.FC<ActionResultModalProps> = ({
  isOpen,
  onClose,
  actionType,
  onConfirm,
  loading,
  result,
  details,
}) => {
  if (!isOpen || !details) return null;

  const actionName = details.recovery.recommended_action || details.recovery.current_action || 'RETRY_PAYMENT';

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={result ? 'Action Execution Result' : `Confirm ${actionType} Action`}
      maxWidth="md"
    >
      {!result ? (
        <div className="space-y-4 text-xs">
          <div className="p-4 bg-sky-50/70 border border-sky-200 rounded-xl space-y-2">
            <h4 className="font-bold text-slate-900 text-sm">Execute Recovery Intervention?</h4>
            <p className="text-slate-600 leading-relaxed">
              This action will evaluate policy safety constraints and execute the recovery attempt via the backend engine.
            </p>
          </div>

          <div className="space-y-2 border-t border-b border-slate-100 py-3">
            <div className="flex justify-between">
              <span className="text-slate-500">Case ID:</span>
              <span className="font-mono font-bold text-slate-900">{details.case_id}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Amount at Risk:</span>
              <span className="font-bold text-slate-900">{formatCurrency(details.recovery.amount_at_risk)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Action:</span>
              <span className="font-bold text-sky-600">{formatActionName(actionName)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Policy Engine Check:</span>
              <span className="font-bold text-emerald-600">Active</span>
            </div>
          </div>

          <div className="flex justify-end space-x-2 pt-2">
            <Button variant="outline" onClick={onClose} disabled={loading}>
              Cancel
            </Button>
            <Button variant="primary" loading={loading} onClick={onConfirm}>
              Confirm & Execute Action
            </Button>
          </div>
        </div>
      ) : (
        <div className="space-y-5 text-xs">
          {result.final_status === 'RECOVERED' ? (
            <div className="p-5 bg-emerald-50 border border-emerald-300 rounded-xl text-center space-y-2 animate-fade-in">
              <CheckCircle2 className="w-12 h-12 text-emerald-600 mx-auto" />
              <h4 className="text-lg font-extrabold text-slate-900">✓ REVENUE RECOVERED</h4>
              <p className="text-2xl font-black text-emerald-600 font-mono">
                {formatCurrency(result.amount_recovered || details.recovery.amount_at_risk)}
              </p>
              <p className="text-xs text-slate-600 max-w-xs mx-auto">
                Payment successfully recovered via automated simulation retry. Case marked as RECOVERED.
              </p>
            </div>
          ) : result.final_status === 'ESCALATED' ? (
            <div className="p-5 bg-amber-50 border border-amber-300 rounded-xl text-center space-y-2 animate-fade-in">
              <AlertOctagon className="w-12 h-12 text-amber-600 mx-auto" />
              <h4 className="text-base font-bold text-slate-900">ESCALATED TO HUMAN REVIEW</h4>
              <p className="text-xs text-slate-600">
                Action was overridden or escalated to human operators due to policy safety constraints.
              </p>
            </div>
          ) : (
            <div className="p-5 bg-slate-50 border border-slate-300 rounded-xl text-center space-y-2">
              <ShieldAlert className="w-12 h-12 text-sky-600 mx-auto" />
              <h4 className="text-base font-bold text-slate-900">Action Step Executed</h4>
              <p className="text-xs text-slate-600">
                Action executed: <strong>{result.action_taken}</strong>. Case status: <strong>{result.final_status}</strong>.
              </p>
            </div>
          )}

          <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 space-y-1 text-slate-700 font-mono text-[11px]">
            <div>Status: <strong className="text-slate-900">{result.final_status}</strong></div>
            <div>Action Taken: <strong className="text-slate-900">{result.action_taken}</strong></div>
            {result.message && <div>Message: {result.message}</div>}
          </div>

          <div className="flex justify-end">
            <Button variant="primary" onClick={onClose}>
              Done
            </Button>
          </div>
        </div>
      )}
    </Modal>
  );
};
