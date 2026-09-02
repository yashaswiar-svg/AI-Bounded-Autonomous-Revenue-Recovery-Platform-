import React, { useState } from 'react';
import { Menu, RefreshCw, Bot, Zap } from 'lucide-react';
import { AgentStatus } from '../../types';
import { recoveryApi } from '../../api/recovery';

interface HeaderProps {
  title: string;
  agentStatus: AgentStatus | null;
  onRefresh: () => void;
  onMenuToggle: () => void;
  isRefreshing?: boolean;
}

export const Header: React.FC<HeaderProps> = ({
  title,
  agentStatus,
  onRefresh,
  onMenuToggle,
  isRefreshing = false,
}) => {
  const [isResetting, setIsResetting] = useState(false);
  const isOnline = agentStatus?.status === 'READY';
  const aiMode = agentStatus?.ai_mode || 'FALLBACK';

  const handleResetDemo = async () => {
    if (!window.confirm('Reset demo state back to initial open recovery cases?')) {
      return;
    }
    setIsResetting(true);
    try {
      await recoveryApi.resetDemoState();
      onRefresh();
      window.location.reload();
    } catch (err) {
      console.error('Failed to reset demo state:', err);
      alert('Failed to reset demo state.');
    } finally {
      setIsResetting(false);
    }
  };

  return (
    <header className="h-16 bg-white border-b border-brand-100/80 sticky top-0 z-30 flex items-center justify-between px-4 sm:px-6">
      <div className="flex items-center space-x-3">
        <button
          onClick={onMenuToggle}
          className="p-2 rounded-lg text-slate-500 hover:text-brand-600 hover:bg-brand-50 lg:hidden"
        >
          <Menu className="w-5 h-5" />
        </button>
        <h1 className="text-xl font-extrabold text-slate-900 tracking-tight">{title}</h1>
      </div>

      <div className="flex items-center space-x-3">
        {/* Demo Mode & Quick Reset Button */}
        <button
          onClick={handleResetDemo}
          disabled={isResetting}
          className="hidden md:inline-flex items-center px-3 py-1.5 text-xs font-semibold text-brand-700 bg-brand-50 border border-brand-200 rounded-xl hover:bg-brand-100 transition-colors shadow-2xs"
          title="Reset demo dataset to initial state for presentation"
        >
          <Zap className="w-3.5 h-3.5 mr-1 text-brand-600 animate-pulse" />
          <span>{isResetting ? 'Resetting...' : 'Reset Demo State'}</span>
        </button>

        {/* Agent Status Badge */}
        <div className="hidden sm:flex items-center space-x-2 px-3.5 py-1.5 bg-brand-50/70 rounded-full border border-brand-200/80 text-xs">
          <Bot className="w-4 h-4 text-brand-600" />
          <span className="flex items-center space-x-1.5 font-semibold text-brand-900">
            <span className={`inline-block w-2 h-2 rounded-full ${isOnline ? 'bg-emerald-500' : 'bg-amber-500'}`} />
            <span>AI Agent: {isOnline ? 'Online' : 'Initializing'}</span>
          </span>
          <span className="text-brand-300">|</span>
          <span className="text-brand-700 font-mono text-[11px]">
            Mode: <strong className="text-brand-950 font-bold">{aiMode}</strong>
          </span>
        </div>

        {/* Refresh Button */}
        <button
          onClick={onRefresh}
          disabled={isRefreshing}
          className="inline-flex items-center px-3 py-1.5 text-xs font-semibold text-slate-700 bg-white border border-slate-200 rounded-xl hover:bg-brand-50 hover:text-brand-700 transition-colors shadow-2xs"
          title="Refresh dashboard data"
        >
          <RefreshCw className={`w-3.5 h-3.5 mr-1.5 text-slate-500 ${isRefreshing ? 'animate-spin' : ''}`} />
          <span>Refresh</span>
        </button>
      </div>
    </header>
  );
};
