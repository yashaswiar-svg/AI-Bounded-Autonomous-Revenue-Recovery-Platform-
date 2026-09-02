import React from 'react';
import { Bot, Lightbulb, CheckCircle2 } from 'lucide-react';
import { RecoveryCaseDetails } from '../../types';
import { formatActionName } from '../../utils/status';

interface DecisionCardProps {
  details: RecoveryCaseDetails;
}

export const DecisionCard: React.FC<DecisionCardProps> = ({ details }) => {
  const recommendedAction = details.recovery.recommended_action || details.recovery.current_action || 'RETRY_PAYMENT';
  const probPct = (details.recovery.recovery_probability * 100).toFixed(0);

  return (
    <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs">
      <div className="flex items-center justify-between mb-3 border-b border-slate-100 pb-3">
        <div className="flex items-center space-x-2">
          <div className="p-2 bg-sky-50 rounded-lg text-sky-600">
            <Bot className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-slate-900">AI Recommended Action</h3>
            <p className="text-xs text-slate-500">Optimal recovery intervention proposal</p>
          </div>
        </div>
        <div className="text-right">
          <span className="text-[10px] font-semibold uppercase text-slate-400 block">ML Probability</span>
          <span className="text-xs font-bold text-emerald-600">{probPct}% Success Probability</span>
        </div>
      </div>

      <div className="space-y-3 text-xs">
        <div>
          <span className="text-slate-400 font-semibold block uppercase tracking-wider text-[10px] mb-1">
            Proposed Action
          </span>
          <span className="inline-block px-3 py-1.5 bg-sky-600 text-white rounded-lg font-bold text-sm shadow-2xs">
            {formatActionName(recommendedAction)}
          </span>
        </div>

        <div>
          <span className="text-slate-400 font-semibold block uppercase tracking-wider text-[10px] mb-1">
            Why did REVIVE take or suggest this action?
          </span>
          <div className="p-3 bg-sky-50/50 rounded-lg border border-sky-100 space-y-1.5">
            <div className="flex items-start space-x-2">
              <Lightbulb className="w-4 h-4 text-sky-600 shrink-0 mt-0.5" />
              <p className="text-slate-800 font-medium leading-relaxed">
                Customer has a strong historical payment success rate ({(details.customer.previous_success_rate * 100).toFixed(0)}%)
                and payment retry count ({details.payment.retry_count}) is below the policy safety limit.
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center space-x-2 text-slate-500 text-[11px] pt-1">
          <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
          <span>Expected outcome: High probability of automated recovery completion.</span>
        </div>
      </div>
    </div>
  );
};
