import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { Dashboard } from './pages/Dashboard';
import { RecoveryCases } from './pages/RecoveryCases';
import { RecoveryCaseDetails } from './pages/RecoveryCaseDetails';
import { AgentActivityPage } from './pages/AgentActivity';
import { Analytics } from './pages/Analytics';
import { Settings } from './pages/Settings';
import { useAgent } from './hooks/useAgent';

// Error Boundary Component
class ErrorBoundary extends React.Component<
  { children: React.ReactNode },
  { hasError: boolean; error: Error | null }
> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('Frontend ErrorBoundary caught error:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center bg-slate-50 p-6">
          <div className="max-w-md w-full p-8 bg-white rounded-xl border border-slate-200 shadow-xl text-center space-y-4">
            <h2 className="text-xl font-bold text-slate-900">Something went wrong</h2>
            <p className="text-xs text-slate-500">
              An unexpected UI rendering error occurred. You can reload the page to restore state.
            </p>
            <button
              onClick={() => window.location.reload()}
              className="px-4 py-2 bg-slate-900 text-white rounded-lg text-xs font-semibold hover:bg-slate-800"
            >
              Reload Page
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

// Inner App content layout with title mapping
const AppLayout: React.FC = () => {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const { status: agentStatus, refetch: refetchAgent, loading: isRefreshing } = useAgent(30000);
  const location = useLocation();

  const getPageTitle = (pathname: string) => {
    if (pathname === '/' || pathname === '/dashboard') return 'Dashboard';
    if (pathname.startsWith('/recovery/')) return 'Recovery Case Details';
    if (pathname === '/recovery') return 'Recovery Cases Queue';
    if (pathname === '/agent') return 'AI Agent & Activity';
    if (pathname === '/analytics') return 'Recovery Analytics';
    if (pathname === '/settings') return 'System Settings';
    return 'REVIVE AI';
  };

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Sidebar */}
      <Sidebar isOpen={isSidebarOpen} onClose={() => setIsSidebarOpen(false)} />

      {/* Main Content Area */}
      <div className="flex-1 lg:pl-64 flex flex-col min-w-0">
        <Header
          title={getPageTitle(location.pathname)}
          agentStatus={agentStatus}
          onRefresh={refetchAgent}
          onMenuToggle={() => setIsSidebarOpen(!isSidebarOpen)}
          isRefreshing={isRefreshing}
        />

        <main className="flex-1 pb-12">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/dashboard" element={<Navigate to="/" replace />} />
            <Route path="/recovery" element={<RecoveryCases />} />
            <Route path="/recovery/:caseId" element={<RecoveryCaseDetails />} />
            <Route path="/agent" element={<AgentActivityPage />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
};

export const App: React.FC = () => {
  return (
    <ErrorBoundary>
      <Router>
        <AppLayout />
      </Router>
    </ErrorBoundary>
  );
};

export default App;
