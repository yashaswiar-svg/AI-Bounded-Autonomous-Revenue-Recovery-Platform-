import React from 'react';
import { ArrowDown, AlertTriangle, Target, Zap, CheckCircle2 } from 'lucide-react';
import { RecoveryMetrics } from '../../types';
import { formatCompactCurrency } from '../../utils/currency';

interface RecoveryFunnelProps {
  metrics: RecoveryMetrics | null;
}

export const RecoveryFunnel: React.FC<RecoveryFunnelProps> = ({ metrics }) => {
  const failedPayments = (metrics?.active_cases || 0) + (metrics?.recovered_cases || 0) + (metrics?.escalated_cases || 0) + (metrics?.stopped_cases || 0);
  const recoveryOpportunities = (metrics?.active_cases || 0) + (metrics?.recovered_cases || 0);
  const actionsExecuted = metrics?.total_actions || 0;
  const recoveredCases = metrics?.recovered_cases || 0;
  const recoveredRevenue = metrics?.actual_recovered_revenue || 0;

  const funnelSteps = [
    {
      label: 'Failed Payments Found',
      count: `${failedPayments.toLocaleString()} Payments`,
      value: formatCompactCurrency(metrics?.total_revenue_at_risk || 0),
      icon: AlertTriangle,
      color: 'bg-red-50 text-red-600 border-red-200',
    },
    {
      label: 'Payments Ready to Fix',
      count: `${recoveryOpportunities.toLocaleString()} Opportunities`,
      value: formatCompactCurrency(metrics?.expected_recovery || 0),
      icon: Target,
      color: 'bg-amber-50 text-amber-600 border-amber-200',
    },
    {
      label: 'AI Actions Executed',
      count: `${actionsExecuted.toLocaleString()} Actions`,
      value: `${metrics?.successful_actions || 0} Successful`,
      icon: Zap,
      color: 'bg-sky-50 text-sky-600 border-sky-200',
    },
    {
      label: 'Money Successfully Collected',
      count: `${recoveredCases.toLocaleString()} Cases Fixed`,
      value: formatCompactCurrency(recoveredRevenue),
      icon: CheckCircle2,
      color: 'bg-emerald-50 text-emerald-600 border-emerald-200',
    },
  ];

  return (
    <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-slate-900">Recovery Progress Summary</h3>
        <p className="text-xs text-slate-500">Step-by-step progress from failed payment to collected cash</p>
      </div>

      <div className="space-y-2">
        {funnelSteps.map((step, idx) => {
          const StepIcon = step.icon;
          return (
            <React.Fragment key={step.label}>
              <div className={`p-3.5 rounded-lg border ${step.color} flex items-center justify-between transition-all`}>
                <div className="flex items-center space-x-3">
                  <div className="p-2 rounded-md bg-white shadow-2xs">
                    <StepIcon className="w-4 h-4" />
                  </div>
                  <div>
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-700">
                      {step.label}
                    </h4>
                    <span className="text-sm font-bold text-slate-900">{step.count}</span>
                  </div>
                </div>

                <div className="text-right">
                  <span className="text-xs text-slate-500 block">Amount</span>
                  <span className="text-sm font-extrabold text-slate-900 font-mono">
                    {step.value}
                  </span>
                </div>
              </div>

              {idx < funnelSteps.length - 1 && (
                <div className="flex justify-center my-0.5">
                  <ArrowDown className="w-4 h-4 text-slate-300 animate-pulse" />
                </div>
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};
