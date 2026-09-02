import React from 'react';
import { ShieldCheck, ShieldAlert, Check, X, AlertTriangle } from 'lucide-react';
import { RecoveryCaseDetails } from '../../types';
import { formatCurrency } from '../../utils/currency';
import { formatActionName } from '../../utils/status';

interface PolicyCardProps {
  details: RecoveryCaseDetails;
}

export const PolicyCard: React.FC<PolicyCardProps> = ({ details }) => {
  const retryCount = details.payment.retry_count || 0;
  const maxRetries = 3;
  const contactAttempts = details.recovery.contact_attempts || 0;
  const maxContacts = 2;
  const isOptedOut = details.customer.opted_out;
  const amountAtRisk = details.recovery.amount_at_risk;
  const isHighValue = amountAtRisk >= 20000;

  // Determine if policy engine blocked AI proposal
  const isBlocked =
    retryCount >= maxRetries ||
    contactAttempts >= maxContacts ||
    isOptedOut ||
    isHighValue ||
    details.recovery.status === 'ESCALATED';

  const proposedAction = details.recovery.recommended_action || 'RETRY_PAYMENT';
  const finalAction = details.recovery.current_action || (isBlocked ? 'ESCALATE_HUMAN' : proposedAction);

  return (
    <div className={`p-5 rounded-xl border shadow-2xs ${isBlocked ? 'bg-amber-50/40 border-amber-200' : 'bg-white border-slate-200'}`}>
      <div className="flex items-center justify-between mb-4 border-b border-slate-100 pb-3">
        <div className="flex items-center space-x-2">
          <div className={`p-2 rounded-lg ${isBlocked ? 'bg-amber-100 text-amber-700' : 'bg-emerald-50 text-emerald-600'}`}>
            {isBlocked ? <ShieldAlert className="w-5 h-5" /> : <ShieldCheck className="w-5 h-5" />}
          </div>
          <div>
            <h3 className="text-base font-semibold text-slate-900">Deterministic Policy Engine Check</h3>
            <p className="text-xs text-slate-500">Safety guardrails & boundary compliance</p>
          </div>
        </div>

        <div className="text-right">
          {isBlocked ? (
            <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-800 border border-amber-300">
              <X className="w-3.5 h-3.5 mr-1 text-amber-700" />
              Action Blocked / Overridden
            </span>
          ) : (
            <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
              <Check className="w-3.5 h-3.5 mr-1 text-emerald-700" />
              Action Permitted
            </span>
          )}
        </div>
      </div>

      {/* Visually impressive Policy Override Banner if Blocked */}
      {isBlocked && (
        <div className="mb-4 p-4 bg-white border border-amber-300 rounded-lg shadow-2xs space-y-3">
          <div className="flex items-center space-x-2 text-xs font-bold text-amber-800">
            <AlertTriangle className="w-4 h-4 text-amber-600" />
            <span>POLICY ENGINE OVERRIDE DEMO</span>
          </div>

          <div className="grid grid-cols-3 gap-2 text-center text-xs pt-1">
            <div className="p-2 bg-slate-50 rounded border border-slate-200">
              <span className="text-[10px] text-slate-400 block font-semibold">AI Recommended</span>
              <span className="font-bold text-slate-800">{formatActionName(proposedAction)}</span>
            </div>

            <div className="p-2 bg-red-50 rounded border border-red-200 flex flex-col justify-center items-center">
              <span className="text-[10px] text-red-500 block font-semibold">Policy Engine</span>
              <span className="font-bold text-red-700 flex items-center">
                <X className="w-3.5 h-3.5 mr-0.5" /> BLOCKED
              </span>
            </div>

            <div className="p-2 bg-amber-100 rounded border border-amber-300">
              <span className="text-[10px] text-amber-800 block font-semibold">Final Action</span>
              <span className="font-bold text-amber-900">{formatActionName(finalAction)}</span>
            </div>
          </div>

          <p className="text-[11px] text-slate-600 bg-amber-50 p-2 rounded">
            <strong>Reason:</strong> Safety policy limit reached. AI proposed action was overrode to ensure human supervision.
          </p>
        </div>
      )}

      {/* Rules Check Breakdown Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
        <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
          <span className="text-slate-500 block text-[11px]">Payment Retries</span>
          <span className="font-bold text-slate-900 text-sm">
            {retryCount} / {maxRetries}
          </span>
          <span className={`text-[10px] font-semibold block mt-0.5 ${retryCount >= maxRetries ? 'text-red-600' : 'text-emerald-600'}`}>
            {retryCount >= maxRetries ? 'Limit Reached' : 'Within Limit'}
          </span>
        </div>

        <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
          <span className="text-slate-500 block text-[11px]">Contact Attempts</span>
          <span className="font-bold text-slate-900 text-sm">
            {contactAttempts} / {maxContacts}
          </span>
          <span className={`text-[10px] font-semibold block mt-0.5 ${contactAttempts >= maxContacts ? 'text-red-600' : 'text-emerald-600'}`}>
            {contactAttempts >= maxContacts ? 'Limit Reached' : 'Within Limit'}
          </span>
        </div>

        <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
          <span className="text-slate-500 block text-[11px]">Customer Opt-Out</span>
          <span className="font-bold text-slate-900 text-sm">
            {isOptedOut ? 'YES' : 'NO'}
          </span>
          <span className={`text-[10px] font-semibold block mt-0.5 ${isOptedOut ? 'text-red-600' : 'text-emerald-600'}`}>
            {isOptedOut ? 'Opted Out' : 'Active'}
          </span>
        </div>

        <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
          <span className="text-slate-500 block text-[11px]">High Value (&ge;₹20k)</span>
          <span className="font-bold text-slate-900 text-sm">
            {isHighValue ? 'YES' : 'NO'}
          </span>
          <span className={`text-[10px] font-semibold block mt-0.5 ${isHighValue ? 'text-amber-600' : 'text-emerald-600'}`}>
            {isHighValue ? 'Human Review' : 'Standard'}
          </span>
        </div>
      </div>
    </div>
  );
};
