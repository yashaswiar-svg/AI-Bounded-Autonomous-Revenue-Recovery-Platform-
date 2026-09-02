import React, { useState } from 'react';
import { PageContainer } from '../components/layout/PageContainer';
import { RecoveryTable } from '../components/recovery/RecoveryTable';
import { LoadingState } from '../components/common/LoadingState';
import { ErrorState } from '../components/common/ErrorState';
import { Button } from '../components/common/Button';
import { useRecoveryOpportunities } from '../hooks/useRecovery';
import { Search, Filter, ChevronLeft, ChevronRight, RefreshCw } from 'lucide-react';

export const RecoveryCases: React.FC = () => {
  const [riskFilter, setRiskFilter] = useState<string>('ALL');
  const [statusFilter, setStatusFilter] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [page, setPage] = useState<number>(1);
  const pageSize = 20;

  const queryParams = {
    risk_level: riskFilter !== 'ALL' ? riskFilter : undefined,
    status: statusFilter !== 'ALL' ? statusFilter : undefined,
    limit: pageSize,
    offset: (page - 1) * pageSize,
  };

  const { cases, total, loading, error, refetch } = useRecoveryOpportunities(queryParams);

  // Filter client side for instant search query matching
  const filteredCases = cases.filter((c) => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return (
      c.case_id.toLowerCase().includes(q) ||
      c.customer_id.toLowerCase().includes(q) ||
      (c.diagnosis && c.diagnosis.toLowerCase().includes(q))
    );
  });

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  return (
    <PageContainer>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 tracking-tight">Recovery Opportunities</h2>
          <p className="text-xs text-slate-500">
            Browse and filter all failed payment recovery cases ({total.toLocaleString()} total cases)
          </p>
        </div>

        <Button variant="outline" size="sm" onClick={() => refetch()} icon={<RefreshCw className="w-3.5 h-3.5" />}>
          Refresh Queue
        </Button>
      </div>

      {/* Filter Bar */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs space-y-3 sm:space-y-0 sm:flex sm:items-center sm:justify-between sm:space-x-4">
        {/* Search Input */}
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search by Case ID or Customer ID..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-9 pr-4 py-2 text-xs border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-slate-900"
          />
        </div>

        {/* Risk Filter Buttons */}
        <div className="flex items-center space-x-1 text-xs">
          <span className="text-slate-400 font-semibold mr-1 flex items-center">
            <Filter className="w-3.5 h-3.5 mr-1" /> Risk:
          </span>
          {['ALL', 'HIGH', 'MEDIUM', 'LOW'].map((risk) => (
            <button
              key={risk}
              onClick={() => {
                setRiskFilter(risk);
                setPage(1);
              }}
              className={`px-2.5 py-1 rounded-md font-semibold transition-colors ${
                riskFilter === risk
                  ? 'bg-slate-900 text-white'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
              }`}
            >
              {risk}
            </button>
          ))}
        </div>

        {/* Status Filter Buttons */}
        <div className="flex items-center space-x-1 text-xs">
          <span className="text-slate-400 font-semibold mr-1">Status:</span>
          {['ALL', 'OPEN', 'IN_PROGRESS', 'RECOVERED', 'ESCALATED', 'STOPPED'].map((status) => (
            <button
              key={status}
              onClick={() => {
                setStatusFilter(status);
                setPage(1);
              }}
              className={`px-2 py-1 rounded-md font-semibold transition-colors ${
                statusFilter === status
                  ? 'bg-slate-900 text-white'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
              }`}
            >
              {status.replace('_', ' ')}
            </button>
          ))}
        </div>
      </div>

      {/* Main Table */}
      {loading ? (
        <LoadingState message="Fetching recovery cases..." />
      ) : error ? (
        <ErrorState message={error} onRetry={() => refetch()} />
      ) : (
        <>
          <RecoveryTable cases={filteredCases} />

          {/* Pagination Controls */}
          <div className="flex items-center justify-between bg-white px-4 py-3 rounded-xl border border-slate-200 text-xs">
            <span className="text-slate-500">
              Showing {filteredCases.length > 0 ? (page - 1) * pageSize + 1 : 0} –{' '}
              {Math.min(page * pageSize, total)} of {total.toLocaleString()} cases
            </span>

            <div className="flex items-center space-x-2">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => setPage(page - 1)}
                icon={<ChevronLeft className="w-3.5 h-3.5" />}
              >
                Previous
              </Button>
              <span className="font-bold text-slate-700 px-2">
                Page {page} of {totalPages}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= totalPages}
                onClick={() => setPage(page + 1)}
              >
                Next <ChevronRight className="w-3.5 h-3.5 ml-1" />
              </Button>
            </div>
          </div>
        </>
      )}
    </PageContainer>
  );
};
