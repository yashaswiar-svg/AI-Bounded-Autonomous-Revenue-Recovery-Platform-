import React from 'react';
import { AgentActivity as AgentActivityType } from '../../types';
import { formatTimeOnly } from '../../utils/dates';
import { Bot, CheckCircle, AlertOctagon, ArrowRight, ShieldCheck } from 'lucide-react';
import { Link } from 'react-router-dom';

interface AgentActivityProps {
  activities: AgentActivityType[];
  loading?: boolean;
}

export const AgentActivity: React.FC<AgentActivityProps> = ({ activities, loading }) => {
  if (loading) {
    return (
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs h-full animate-pulse">
        <div className="h-5 bg-slate-200 rounded w-1/3 mb-4" />
        <div className="space-y-3">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-12 bg-slate-100 rounded-lg" />
          ))}
        </div>
      </div>
    );
  }

  const displayList = activities.slice(0, 5);

  return (
    <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs flex flex-col justify-between h-full">
      <div>
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-2">
            <Bot className="w-5 h-5 text-brand-600" />
            <h3 className="text-base font-semibold text-slate-900">Live AI Action Feed</h3>
          </div>
          <Link
            to="/agent"
            className="text-xs font-semibold text-brand-600 hover:text-brand-800 inline-flex items-center"
          >
            View All <ArrowRight className="w-3 h-3 ml-1" />
          </Link>
        </div>

        {displayList.length === 0 ? (
          <p className="text-xs text-slate-500 py-8 text-center">
            No AI activity recorded yet. Fix a case or run batch recovery to observe live actions.
          </p>
        ) : (
          <div className="space-y-2.5">
            {displayList.map((item) => {
              const isSuccess =
                item.result?.includes('SUCCESS') ||
                item.result?.includes('RECOVERED') ||
                item.result?.includes('SENT');

              const isEscalation = item.result?.includes('ESCALATE') || item.action?.includes('REJECTED');

              return (
                <div
                  key={item.id}
                  className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-start justify-between text-xs transition-hover"
                >
                  <div className="flex items-start space-x-2.5">
                    {isSuccess ? (
                      <CheckCircle className="w-4 h-4 text-emerald-500 mt-0.5 shrink-0" />
                    ) : isEscalation ? (
                      <AlertOctagon className="w-4 h-4 text-amber-500 mt-0.5 shrink-0" />
                    ) : (
                      <ShieldCheck className="w-4 h-4 text-sky-500 mt-0.5 shrink-0" />
                    )}
                    <div>
                      <div className="flex items-center space-x-2">
                        <Link
                          to={`/recovery/${item.case_id}`}
                          className="font-bold text-slate-900 hover:underline font-mono"
                        >
                          {item.case_id}
                        </Link>
                        <span className="text-[10px] text-slate-400">
                          {formatTimeOnly(item.timestamp)}
                        </span>
                      </div>
                      <p className="text-slate-600 mt-0.5 line-clamp-1 font-medium">
                        {item.action}: <span className="font-semibold text-slate-900">{item.result}</span>
                      </p>
                      {item.reason && (
                        <p className="text-[11px] text-slate-400 line-clamp-1 mt-0.5">
                          {item.reason}
                        </p>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400">
        <span>Safety Guardrails Active</span>
        <span className="flex items-center">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 mr-1.5"></span>
          Live Auto-Update
        </span>
      </div>
    </div>
  );
};
