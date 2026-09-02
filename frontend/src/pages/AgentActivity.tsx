import React from 'react';
import { PageContainer } from '../components/layout/PageContainer';
import { LoadingState } from '../components/common/LoadingState';
import { ErrorState } from '../components/common/ErrorState';
import { useAgent } from '../hooks/useAgent';
import { formatTimeOnly, formatDate } from '../utils/dates';
import { Bot, ShieldCheck, Cpu, ArrowRight, CheckCircle2, AlertOctagon, Activity, Zap } from 'lucide-react';
import { Link } from 'react-router-dom';

export const AgentActivityPage: React.FC = () => {
  const { status, activity, loading, error, refetch } = useAgent(10000);

  if (loading && !status) {
    return <LoadingState message="Connecting to REVIVE AI agent..." />;
  }

  if (error && !status) {
    return <ErrorState message={error} onRetry={() => refetch()} />;
  }

  const isOnline = status?.status === 'READY';
  const aiMode = status?.ai_mode || 'FALLBACK';

  const workflowStages = [
    { label: 'DETECT', desc: 'Identify revenue at risk' },
    { label: 'DIAGNOSE', desc: 'Analyze failure root cause' },
    { label: 'DECIDE', desc: 'Recommend recovery action' },
    { label: 'POLICY CHECK', desc: 'Enforce safety guardrails' },
    { label: 'EXECUTE', desc: 'Simulate recovery retry' },
    { label: 'OBSERVE', desc: 'Evaluate execution outcome' },
    { label: 'RESOLVE', desc: 'Recover, Escalate, or Stop' },
  ];

  return (
    <PageContainer>
      <div>
        <h2 className="text-xl font-bold text-slate-900 tracking-tight">REVIVE AI Agent</h2>
        <p className="text-xs text-slate-500">Bounded autonomous revenue recovery agent configuration & live activity stream</p>
      </div>

      {/* Agent Config & Status Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 bg-white rounded-xl border border-slate-200 shadow-2xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-slate-400 uppercase">Agent Status</span>
            <Bot className="w-4 h-4 text-sky-600" />
          </div>
          <div className="flex items-center space-x-2">
            <span className={`w-2.5 h-2.5 rounded-full ${isOnline ? 'bg-emerald-500 animate-pulse' : 'bg-amber-500'}`} />
            <span className="text-base font-bold text-slate-900">{isOnline ? 'Online & Ready' : 'Initializing'}</span>
          </div>
          <span className="text-[11px] text-slate-400 block mt-1">Listening for failed payment cases</span>
        </div>

        <div className="p-4 bg-white rounded-xl border border-slate-200 shadow-2xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-slate-400 uppercase">AI Mode</span>
            <Cpu className="w-4 h-4 text-sky-600" />
          </div>
          <span className="text-base font-bold text-slate-900 font-mono">{aiMode}</span>
          <span className="text-[11px] text-slate-400 block mt-1">
            {aiMode === 'LLM' ? 'OpenAI GPT Active' : 'Deterministic Rule Fallback Engine'}
          </span>
        </div>

        <div className="p-4 bg-white rounded-xl border border-slate-200 shadow-2xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-slate-400 uppercase">Policy Guardrails</span>
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
          </div>
          <span className="text-base font-bold text-emerald-600">Active (100% Policy Enforced)</span>
          <span className="text-[11px] text-slate-400 block mt-1">Zero unvalidated database mutations</span>
        </div>

        <div className="p-4 bg-white rounded-xl border border-slate-200 shadow-2xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-slate-400 uppercase">Safety Limits</span>
            <Zap className="w-4 h-4 text-amber-600" />
          </div>
          <div className="text-xs space-y-0.5 font-medium text-slate-700">
            <div>Max Retries: <strong className="text-slate-900">{status?.max_retry_attempts}</strong></div>
            <div>Max Contacts: <strong className="text-slate-900">{status?.max_contact_attempts}</strong></div>
          </div>
        </div>
      </div>

      {/* Visual State Machine Workflow */}
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs">
        <h3 className="text-base font-semibold text-slate-900 mb-1">Agent Workflow Architecture</h3>
        <p className="text-xs text-slate-500 mb-5">Bounded recovery state machine execution pipeline</p>

        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2 text-center text-xs">
          {workflowStages.map((stage, idx) => (
            <div key={stage.label} className="relative">
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 h-full flex flex-col justify-between">
                <span className="w-5 h-5 bg-sky-600 text-white rounded-full font-bold text-[10px] mx-auto flex items-center justify-center mb-1">
                  {idx + 1}
                </span>
                <span className="font-bold text-slate-900 uppercase tracking-wider text-[11px]">
                  {stage.label}
                </span>
                <span className="text-[10px] text-slate-500 mt-1 leading-snug">
                  {stage.desc}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Live Agent Stream Activity Log */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-2xs p-5">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-base font-semibold text-slate-900">Live Agent Decision & Activity Stream</h3>
          <span className="text-xs text-slate-400">{activity.length} events recorded</span>
        </div>

        {activity.length === 0 ? (
          <div className="p-8 text-center text-slate-400 text-xs">
            No agent activity recorded yet. Run a recovery case to view decision events.
          </div>
        ) : (
          <div className="space-y-2">
            {activity.map((item) => (
              <div
                key={item.id}
                className="p-3.5 bg-slate-50 rounded-lg border border-slate-100 flex items-start justify-between text-xs transition-colors hover:bg-slate-100/60"
              >
                <div className="flex items-start space-x-3">
                  <div className="p-2 bg-white rounded-md border border-slate-200 shadow-2xs">
                    <Activity className="w-4 h-4 text-sky-600" />
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <Link to={`/recovery/${item.case_id}`} className="font-mono font-bold text-slate-900 hover:underline">
                        #{item.case_id}
                      </Link>
                      <span className="text-slate-300">|</span>
                      <span className="font-semibold text-sky-700">{item.action}</span>
                      <span className="text-slate-300">|</span>
                      <span className="font-bold text-slate-800">{item.result}</span>
                    </div>

                    {item.reason && (
                      <p className="text-slate-600 mt-1 text-[11px] leading-relaxed">
                        {item.reason}
                      </p>
                    )}
                  </div>
                </div>

                <div className="text-right whitespace-nowrap text-[11px] text-slate-400 font-mono">
                  {formatDate(item.timestamp)} {formatTimeOnly(item.timestamp)}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </PageContainer>
  );
};
