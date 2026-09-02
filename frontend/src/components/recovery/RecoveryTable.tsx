import React from 'react';
import { useNavigate } from 'react-router-dom';
import { RecoveryCase } from '../../types';
import { formatCurrency } from '../../utils/currency';
import { RiskBadge } from './RiskBadge';
import { StatusBadge } from './StatusBadge';
import { formatActionName } from '../../utils/status';
import { ChevronRight } from 'lucide-react';

interface RecoveryTableProps {
  cases: RecoveryCase[];
  loading?: boolean;
}

export const RecoveryTable: React.FC<RecoveryTableProps> = ({ cases, loading }) => {
  const navigate = useNavigate();

  if (loading) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 animate-pulse">
        {[1, 2, 3, 4, 5, 6].map((i) => (
          <div key={i} className="h-12 bg-slate-100 rounded" />
        ))}
      </div>
    );
  }

  if (!cases || cases.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-slate-500">
        No recovery cases match the specified filters.
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-2xs overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50 text-slate-500 font-semibold uppercase tracking-wider">
              <th className="py-3.5 px-4">Case ID</th>
              <th className="py-3.5 px-4">Customer ID</th>
              <th className="py-3.5 px-4">Amount at Risk</th>
              <th className="py-3.5 px-4">Probability</th>
              <th className="py-3.5 px-4">Expected Value</th>
              <th className="py-3.5 px-4">Risk Tier</th>
              <th className="py-3.5 px-4">Status</th>
              <th className="py-3.5 px-4">Action Proposal</th>
              <th className="py-3.5 px-4 text-right">View</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {cases.map((c) => {
              const probPct = (c.recovery_probability * 100).toFixed(0);
              return (
                <tr
                  key={c.case_id}
                  onClick={() => navigate(`/recovery/${c.case_id}`)}
                  className="hover:bg-slate-50/80 cursor-pointer transition-colors group"
                >
                  <td className="py-3.5 px-4 font-mono font-bold text-slate-900">
                    {c.case_id}
                  </td>
                  <td className="py-3.5 px-4 font-mono text-slate-600">
                    {c.customer_id}
                  </td>
                  <td className="py-3.5 px-4 font-bold text-slate-900">
                    {formatCurrency(c.amount_at_risk)}
                  </td>
                  <td className="py-3.5 px-4 font-semibold text-slate-700">
                    <div className="flex items-center space-x-2">
                      <div className="w-10 bg-slate-100 rounded-full h-1.5 overflow-hidden">
                        <div
                          className="bg-sky-600 h-full rounded-full"
                          style={{ width: `${probPct}%` }}
                        />
                      </div>
                      <span>{probPct}%</span>
                    </div>
                  </td>
                  <td className="py-3.5 px-4 font-mono font-bold text-emerald-600">
                    {formatCurrency(c.expected_recovery_value)}
                  </td>
                  <td className="py-3.5 px-4">
                    <RiskBadge risk={c.risk_level} />
                  </td>
                  <td className="py-3.5 px-4">
                    <StatusBadge status={c.status} />
                  </td>
                  <td className="py-3.5 px-4 font-medium text-slate-700">
                    {formatActionName(c.recommended_action || c.current_action || 'RETRY_PAYMENT')}
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <span className="inline-flex items-center text-slate-400 group-hover:text-slate-900 transition-colors">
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
