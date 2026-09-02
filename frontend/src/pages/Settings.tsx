import React from 'react';
import { PageContainer } from '../components/layout/PageContainer';
import { useAgent } from '../hooks/useAgent';
import { formatCurrency } from '../utils/currency';
import { ShieldCheck, Server, Lock, Cpu, Globe } from 'lucide-react';

export const Settings: React.FC = () => {
  const { status } = useAgent(0);

  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  return (
    <PageContainer>
      <div>
        <h2 className="text-xl font-bold text-slate-900 tracking-tight">System Settings & Policy Configuration</h2>
        <p className="text-xs text-slate-500">Read-only view of deterministic safety policy parameters and backend integration settings</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Recovery Policy Settings Card */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs space-y-4">
          <div className="flex items-center space-x-2 border-b border-slate-100 pb-3">
            <ShieldCheck className="w-5 h-5 text-emerald-600" />
            <div>
              <h3 className="text-base font-semibold text-slate-900">Deterministic Policy Configuration</h3>
              <p className="text-xs text-slate-500">Safety thresholds enforced by backend PolicyEngine</p>
            </div>
          </div>

          <div className="space-y-3 text-xs">
            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between">
              <div>
                <span className="font-bold text-slate-900 block">Maximum Payment Retries</span>
                <span className="text-[11px] text-slate-500">Max allowed retry attempts per payment</span>
              </div>
              <span className="px-2.5 py-1 bg-slate-900 text-white rounded font-mono font-bold">
                {status?.max_retry_attempts || 3}
              </span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between">
              <div>
                <span className="font-bold text-slate-900 block">Maximum Contact Attempts</span>
                <span className="text-[11px] text-slate-500">Max customer outreach messages per case</span>
              </div>
              <span className="px-2.5 py-1 bg-slate-900 text-white rounded font-mono font-bold">
                {status?.max_contact_attempts || 2}
              </span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between">
              <div>
                <span className="font-bold text-slate-900 block">High Value Threshold</span>
                <span className="text-[11px] text-slate-500">Cases exceeding threshold mandate human review</span>
              </div>
              <span className="px-2.5 py-1 bg-amber-100 text-amber-800 border border-amber-300 rounded font-mono font-bold">
                {formatCurrency(status?.high_value_threshold || 20000)}
              </span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between">
              <div>
                <span className="font-bold text-slate-900 block">Max Workflow Duration</span>
                <span className="text-[11px] text-slate-500">Cases older than threshold expire to escalation</span>
              </div>
              <span className="px-2.5 py-1 bg-slate-900 text-white rounded font-mono font-bold">
                7 Days
              </span>
            </div>
          </div>

          <div className="p-3 bg-amber-50 border border-amber-200 rounded-lg flex items-center space-x-2 text-[11px] text-amber-800">
            <Lock className="w-4 h-4 shrink-0 text-amber-600" />
            <span>Policy thresholds are locked by system security policy and cannot be altered from frontend.</span>
          </div>
        </div>

        {/* Backend & Environment Integration Card */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-2xs space-y-4">
          <div className="flex items-center space-x-2 border-b border-slate-100 pb-3">
            <Server className="w-5 h-5 text-sky-600" />
            <div>
              <h3 className="text-base font-semibold text-slate-900">Backend & API Environment</h3>
              <p className="text-xs text-slate-500">Integration endpoints and service parameters</p>
            </div>
          </div>

          <div className="space-y-3 text-xs">
            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
              <span className="text-slate-500 block text-[11px]">API Base URL</span>
              <span className="font-mono font-bold text-slate-900 text-sm block mt-0.5">{apiBaseUrl}</span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between">
              <div>
                <span className="font-bold text-slate-900 block">AI Agent Service</span>
                <span className="text-[11px] text-slate-500">REVIVE Bounded AI Engine</span>
              </div>
              <span className="px-2.5 py-1 bg-emerald-100 text-emerald-800 rounded font-bold">
                {status?.status || 'ONLINE'}
              </span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between">
              <div>
                <span className="font-bold text-slate-900 block">AI Mode</span>
                <span className="text-[11px] text-slate-500">LLM vs Fallback Mode</span>
              </div>
              <span className="px-2.5 py-1 bg-sky-100 text-sky-800 rounded font-mono font-bold">
                {status?.ai_mode || 'FALLBACK'}
              </span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between">
              <div>
                <span className="font-bold text-slate-900 block">Simulators Active</span>
                <span className="text-[11px] text-slate-500">Payment & Communication Simulators</span>
              </div>
              <span className="px-2.5 py-1 bg-emerald-100 text-emerald-800 rounded font-bold">
                ACTIVE
              </span>
            </div>
          </div>
        </div>
      </div>
    </PageContainer>
  );
};
