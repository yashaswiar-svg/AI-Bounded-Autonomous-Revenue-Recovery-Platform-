import React from 'react';
import { Stethoscope, Activity, Sparkles, CheckCircle2 } from 'lucide-react';
import { RecoveryCaseDetails } from '../../types';

interface DiagnosisCardProps {
  details: RecoveryCaseDetails;
}

export const DiagnosisCard: React.FC<DiagnosisCardProps> = ({ details }) => {
  const failureReason = details.payment.failure_reason;
  const diagnosis = details.recovery.diagnosis || 'Payment processing failed during authorization gateway attempt.';

  // Reason mapping explanations
  const reasonDescriptions: Record<string, string> = {
    INSUFFICIENT_FUNDS: 'Available balance was lower than requested order total.',
    CARD_EXPIRED: 'Stored credit/debit card expiration date has passed.',
    NETWORK_ERROR: 'Temporary gateway or bank communication timeout.',
    BANK_DECLINED: 'Issuing bank refused authorization check.',
    MANDATE_FAILURE: 'Recurring mandate authentication was unsuccessful.',
    CHECKOUT_ABANDONMENT: 'Customer initialized payment session but abandoned auth.',
  };

  const explanation = reasonDescriptions[failureReason] || 'Payment failed due to processing error.';

  return (
    <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs">
      <div className="flex items-center justify-between mb-3 border-b border-slate-100 pb-3">
        <div className="flex items-center space-x-2">
          <div className="p-2 bg-sky-50 rounded-lg text-sky-600">
            <Stethoscope className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-slate-900">AI Payment Failure Diagnosis</h3>
            <p className="text-xs text-slate-500">Root cause breakdown & diagnostic telemetry</p>
          </div>
        </div>
        <div className="text-right">
          <span className="text-[10px] font-semibold uppercase text-slate-400 block">Diagnostic Confidence</span>
          <span className="text-xs font-bold text-sky-600">92% High Certainty</span>
        </div>
      </div>

      <div className="space-y-3 text-xs">
        <div className="flex items-center justify-between">
          <div>
            <span className="text-slate-400 font-semibold block uppercase tracking-wider text-[10px] mb-1">
              Failure Reason Code
            </span>
            <span className="inline-block px-2.5 py-1 bg-slate-100 text-slate-800 rounded font-mono font-bold">
              {failureReason}
            </span>
          </div>
          <div className="text-right">
            <span className="text-slate-400 font-semibold block uppercase tracking-wider text-[10px] mb-1">
              Customer History Score
            </span>
            <span className="font-mono font-bold text-emerald-600">
              {(details.customer.previous_success_rate * 100).toFixed(0)}% Historical Success
            </span>
          </div>
        </div>

        <div>
          <span className="text-slate-400 font-semibold block uppercase tracking-wider text-[10px] mb-1">
            Human-Readable Diagnosis
          </span>
          <p className="text-slate-800 font-medium leading-relaxed bg-slate-50 p-3 rounded-lg border border-slate-100">
            "{diagnosis}"
          </p>
        </div>

        {/* Explainability Tags */}
        <div className="pt-2 border-t border-slate-100">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-1.5 flex items-center">
            <Sparkles className="w-3 h-3 text-amber-500 mr-1" />
            Key Factors Driving ML Diagnosis
          </span>
          <div className="flex flex-wrap gap-1.5">
            <span className="px-2 py-0.5 bg-slate-100 text-slate-700 rounded text-[11px]">
              Failure: <strong className="text-slate-900">{failureReason}</strong>
            </span>
            <span className="px-2 py-0.5 bg-slate-100 text-slate-700 rounded text-[11px]">
              Overdue: <strong className="text-slate-900">{details.payment.days_overdue} days</strong>
            </span>
            <span className="px-2 py-0.5 bg-slate-100 text-slate-700 rounded text-[11px]">
              Retry Count: <strong className="text-slate-900">{details.payment.retry_count} / 3</strong>
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};
