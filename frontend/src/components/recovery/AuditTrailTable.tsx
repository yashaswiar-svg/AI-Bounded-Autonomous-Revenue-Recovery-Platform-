import React from 'react';
import { AuditLogItem } from '../../types';
import { formatDateTime } from '../../utils/dates';

interface AuditTrailTableProps {
  logs: AuditLogItem[];
  loading?: boolean;
}

export const AuditTrailTable: React.FC<AuditTrailTableProps> = ({ logs, loading }) => {
  if (loading) {
    return (
      <div className="bg-white p-5 rounded-xl border border-slate-200 animate-pulse space-y-3">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-8 bg-slate-100 rounded" />
        ))}
      </div>
    );
  }

  if (!logs || logs.length === 0) {
    return (
      <div className="bg-white p-6 rounded-xl border border-slate-200 text-center text-slate-500 text-xs">
        No audit log entries found for this case.
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-2xs overflow-hidden">
      <div className="p-4 border-b border-slate-100 bg-slate-50/50">
        <h3 className="text-base font-semibold text-slate-900">Complete Audit Trail</h3>
        <p className="text-xs text-slate-500">Immutable ledger recording every decision, policy result, and action</p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50 text-slate-400 font-semibold uppercase tracking-wider">
              <th className="py-3 px-4">Timestamp</th>
              <th className="py-3 px-4">Agent / Component</th>
              <th className="py-3 px-4">Event</th>
              <th className="py-3 px-4">Decision / Result</th>
              <th className="py-3 px-4">Reasoning & Details</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {logs.map((log) => (
              <tr key={log.id} className="hover:bg-slate-50/60 transition-colors">
                <td className="py-3 px-4 font-mono text-slate-500 whitespace-nowrap">
                  {formatDateTime(log.timestamp)}
                </td>
                <td className="py-3 px-4 font-semibold text-slate-900">
                  {log.agent_name}
                </td>
                <td className="py-3 px-4">
                  <span className="inline-block px-2 py-0.5 bg-slate-100 text-slate-700 rounded font-mono font-semibold text-[11px]">
                    {log.event}
                  </span>
                </td>
                <td className="py-3 px-4 font-bold text-slate-800">
                  {log.decision}
                </td>
                <td className="py-3 px-4 text-slate-600 max-w-md line-clamp-2">
                  {log.reason || '—'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
