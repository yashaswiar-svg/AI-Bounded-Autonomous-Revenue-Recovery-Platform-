import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { RecoveryCase } from '../../types';
import { formatCurrency } from '../../utils/currency';
import { getRiskBadgeColor, getStatusBadgeColor, formatActionName } from '../../utils/status';
import { ArrowRight, ChevronRight } from 'lucide-react';

interface PriorityCasesProps {
  cases: RecoveryCase[];
  loading?: boolean;
}

export const PriorityCases: React.FC<PriorityCasesProps> = ({ cases, loading }) => {
  const navigate = useNavigate();

  if (loading) {
    return (
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs animate-pulse">
        <div className="h-6 bg-slate-200 rounded w-1/4 mb-4" />
        <div className="space-y-3">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="h-12 bg-slate-100 rounded" />
          ))}
        </div>
      </div>
    );
  }

  // Sort by expected_recovery_value DESC and take top 6
  const priorityList = [...cases]
    .sort((a, b) => b.expected_recovery_value - a.expected_recovery_value)
    .slice(0, 6);

  return (
    <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-base font-semibold text-slate-900">
            Top Priority Failed Payments
          </h3>
          <p className="text-xs text-slate-500">
            Failed payments with the highest amount of recoverable money
          </p>
        </div>
        <Link
          to="/recovery"
          className="text-xs font-semibold text-brand-600 hover:text-brand-800 inline-flex items-center"
        >
          View All ({cases.length}) <ArrowRight className="w-3 h-3 ml-1" />
        </Link>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-100 text-slate-400 font-semibold uppercase tracking-wider bg-slate-50/50">
              <th className="py-3 px-3">Case ID</th>
              <th className="py-3 px-3">Lost Amount</th>
              <th className="py-3 px-3">Chance to Recover</th>
              <th className="py-3 px-3">Estimated Value</th>
              <th className="py-3 px-3">Status</th>
              <th className="py-3 px-3">Priority</th>
              <th className="py-3 px-3">Suggested Action</th>
              <th className="py-3 px-3 text-right">View Details</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {priorityList.map((c) => {
              const probPct = (c.recovery_probability * 100).toFixed(0);
              return (
                <tr
                  key={c.case_id}
                  onClick={() => navigate(`/recovery/${c.case_id}`)}
                  className="hover:bg-slate-50/80 cursor-pointer transition-colors group"
                >
                  <td className="py-3 px-3 font-mono font-bold text-slate-900">
                    {c.case_id}
                  </td>
                  <td className="py-3 px-3 font-semibold text-slate-900">
                    {formatCurrency(c.amount_at_risk)}
                  </td>
                  <td className="py-3 px-3">
                    <div className="flex items-center space-x-2">
                      <div className="w-12 bg-slate-100 rounded-full h-1.5 overflow-hidden">
                        <div
                          className="bg-brand-600 h-full rounded-full"
                          style={{ width: `${probPct}%` }}
                        />
                      </div>
                      <span className="font-bold text-slate-700">{probPct}%</span>
                    </div>
                  </td>
                  <td className="py-3 px-3 font-mono font-extrabold text-emerald-600">
                    {formatCurrency(c.expected_recovery_value)}
                  </td>
                  <td className="py-3 px-3">
                    <span
                      className={`inline-flex px-2 py-0.5 rounded text-[10px] font-bold border ${getStatusBadgeColor(
                        c.status
                      )}`}
                    >
                      {c.status}
                    </span>
                  </td>
                  <td className="py-3 px-3">
                    <span
                      className={`inline-flex px-2 py-0.5 rounded text-[10px] font-bold border ${getRiskBadgeColor(
                        c.risk_level
                      )}`}
                    >
                      {c.risk_level}
                    </span>
                  </td>
                  <td className="py-3 px-3 font-medium text-slate-700">
                    {formatActionName(c.recommended_action || c.current_action || 'RETRY_PAYMENT')}
                  </td>
                  <td className="py-3 px-3 text-right">
                    <span className="inline-flex items-center text-slate-400 group-hover:text-slate-900 group-hover:translate-x-0.5 transition-transform">
                      <ChevronRight className="w-4 h-4" />
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
