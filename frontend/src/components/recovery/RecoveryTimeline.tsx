import React from 'react';
import { TimelineEvent } from '../../types';
import { formatTimeOnly, formatDate } from '../../utils/dates';
import { CheckCircle2, AlertOctagon, Bot, ShieldCheck, Activity, XCircle } from 'lucide-react';

interface RecoveryTimelineProps {
  timeline: TimelineEvent[];
  loading?: boolean;
}

export const RecoveryTimeline: React.FC<RecoveryTimelineProps> = ({ timeline, loading }) => {
  if (loading) {
    return (
      <div className="bg-white p-5 rounded-xl border border-slate-200 animate-pulse space-y-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="h-10 bg-slate-100 rounded" />
        ))}
      </div>
    );
  }

  if (!timeline || timeline.length === 0) {
    return (
      <div className="bg-white p-6 rounded-xl border border-slate-200 text-center text-slate-500 text-xs">
        No timeline events available for this case.
      </div>
    );
  }

  const getStageIcon = (stage: string) => {
    switch (stage?.toUpperCase()) {
      case 'RECOVERED':
        return <CheckCircle2 className="w-4 h-4 text-emerald-600" />;
      case 'ESCALATED':
        return <AlertOctagon className="w-4 h-4 text-amber-600" />;
      case 'STOPPED':
        return <XCircle className="w-4 h-4 text-slate-500" />;
      case 'POLICY_CHECKED':
        return <ShieldCheck className="w-4 h-4 text-sky-600" />;
      case 'DIAGNOSED':
      case 'DECISION_MADE':
        return <Bot className="w-4 h-4 text-sky-600" />;
      default:
        return <Activity className="w-4 h-4 text-slate-400" />;
    }
  };

  return (
    <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs">
      <h3 className="text-base font-semibold text-slate-900 mb-1">Recovery Case Timeline</h3>
      <p className="text-xs text-slate-500 mb-6">Vertical lifecycle of agent detection, diagnosis, policy check, and action execution</p>

      <div className="relative border-l-2 border-slate-200 ml-4 space-y-6">
        {timeline.map((event, idx) => (
          <div key={idx} className="relative pl-6 group">
            {/* Timeline Dot Icon */}
            <div className="absolute -left-3 top-0 p-1 bg-white border border-slate-300 rounded-full shadow-2xs group-hover:scale-110 transition-transform">
              {getStageIcon(event.stage)}
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between text-xs mb-1">
              <span className="font-bold text-slate-900 uppercase tracking-wider text-[11px]">
                {event.stage.replace(/_/g, ' ')}
              </span>
              <span className="text-[11px] text-slate-400 font-mono">
                {formatDate(event.timestamp)} {formatTimeOnly(event.timestamp)}
              </span>
            </div>

            <p className="text-xs text-slate-700 font-medium bg-slate-50 p-2.5 rounded-lg border border-slate-100">
              {event.description}
            </p>

            {event.agent && (
              <span className="text-[10px] text-slate-400 mt-1 inline-block">
                Agent: <strong className="text-slate-600">{event.agent}</strong>
              </span>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
