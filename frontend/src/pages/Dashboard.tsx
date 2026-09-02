import React, { useState } from 'react';
import { PageContainer } from '../components/layout/PageContainer';
import { MetricCard } from '../components/dashboard/MetricCard';
import { RevenueChart } from '../components/dashboard/RevenueChart';
import { RecoveryFunnel } from '../components/dashboard/RecoveryFunnel';
import { AgentActivity } from '../components/dashboard/AgentActivity';
import { PriorityCases } from '../components/dashboard/PriorityCases';
import { BatchRunModal } from '../components/dashboard/BatchRunModal';
import { LoadingState } from '../components/common/LoadingState';
import { ErrorState } from '../components/common/ErrorState';
import { Button } from '../components/common/Button';
import { useMetrics } from '../hooks/useMetrics';
import { useAgent } from '../hooks/useAgent';
import { useRecoveryOpportunities } from '../hooks/useRecovery';
import { formatCompactCurrency, formatCurrency } from '../utils/currency';
import { DollarSign, Target, CheckCircle2, TrendingUp, Play } from 'lucide-react';

export const Dashboard: React.FC = () => {
  const { metrics, chartData, loading: metricsLoading, error: metricsError, refetch: refetchMetrics } = useMetrics();
  const { activity, loading: agentLoading, refetch: refetchAgent } = useAgent(15000);
  const { cases, loading: casesLoading, refetch: refetchCases } = useRecoveryOpportunities({ limit: 50 });
  const [isBatchModalOpen, setIsBatchModalOpen] = useState(false);

  const handleRefreshAll = () => {
    refetchMetrics();
    refetchAgent();
    refetchCases();
  };

  if (metricsLoading && !metrics) {
    return <LoadingState message="Loading your money recovery overview..." />;
  }

  if (metricsError && !metrics) {
    return <ErrorState message={metricsError} onRetry={handleRefreshAll} />;
  }

  const revenueAtRisk = metrics?.total_revenue_at_risk || 0;
  const expectedRecovery = metrics?.expected_recovery || 0;
  const recoveredRevenue = metrics?.actual_recovered_revenue || 0;
  const recoveryRatePct = ((metrics?.recovery_rate || 0) * 100).toFixed(1);

  return (
    <PageContainer>
      {/* Top Banner Action Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-6 bg-gradient-to-r from-brand-900 via-brand-700 to-brand-600 text-white rounded-2xl shadow-lg border border-brand-500/30">
        <div>
          <span className="text-xs font-bold text-brand-200 uppercase tracking-widest block mb-1">
            REVIVE Smart Recovery Engine
          </span>
          <h2 className="text-xl sm:text-2xl font-extrabold tracking-tight">
            Automatic Money Recovery
          </h2>
          <p className="text-xs text-brand-100 mt-1 max-w-xl leading-relaxed">
            Find money lost from failed customer payments, predict how much can be collected back, and fix them automatically.
          </p>
        </div>

        <div>
          <Button
            variant="secondary"
            size="lg"
            onClick={() => setIsBatchModalOpen(true)}
            icon={<Play className="w-4 h-4 text-brand-600" />}
            className="shadow-md whitespace-nowrap bg-white text-brand-700 hover:bg-brand-50 border-none font-bold"
          >
            Fix Multiple Payments Now
          </Button>
        </div>
      </div>

      {/* Top 4 Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Money at Risk"
          value={formatCompactCurrency(revenueAtRisk)}
          detailedValue={formatCurrency(revenueAtRisk)}
          subtext="Total money lost from failed customer payments."
          icon={DollarSign}
          colorTheme="red"
        />
        <MetricCard
          title="Estimated Recovery"
          value={formatCompactCurrency(expectedRecovery)}
          detailedValue={formatCurrency(expectedRecovery)}
          subtext="AI prediction of money we can collect back."
          icon={Target}
          colorTheme="sky"
        />
        <MetricCard
          title="Money Recovered"
          value={formatCompactCurrency(recoveredRevenue)}
          detailedValue={formatCurrency(recoveredRevenue)}
          subtext="Real money successfully collected back into your account."
          icon={CheckCircle2}
          colorTheme="emerald"
        />
        <MetricCard
          title="Success Rate"
          value={`${recoveryRatePct}%`}
          subtext="Percentage of lost money successfully collected back."
          icon={TrendingUp}
          colorTheme="amber"
        />
      </div>

      {/* Charts & Funnel Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <RevenueChart data={chartData} />
        </div>
        <div className="lg:col-span-1">
          <RecoveryFunnel metrics={metrics} />
        </div>
      </div>

      {/* Priority Cases & Agent Stream Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <PriorityCases cases={cases} loading={casesLoading} />
        </div>
        <div className="lg:col-span-1">
          <AgentActivity activities={activity} loading={agentLoading} />
        </div>
      </div>

      {/* Batch Run Modal */}
      <BatchRunModal
        isOpen={isBatchModalOpen}
        onClose={() => setIsBatchModalOpen(false)}
        onSuccess={handleRefreshAll}
      />
    </PageContainer>
  );
};
