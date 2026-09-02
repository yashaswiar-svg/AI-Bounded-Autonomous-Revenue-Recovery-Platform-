import { useState, useEffect, useCallback, useRef } from 'react';
import { recoveryApi, OpportunityQueryParams } from '../api/recovery';
import { RecoveryCase, RecoveryCaseDetails, TimelineEvent, AuditLogItem } from '../types';

export const useRecoveryOpportunities = (initialParams: OpportunityQueryParams = {}) => {
  const [cases, setCases] = useState<RecoveryCase[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const paramsKey = JSON.stringify(initialParams);

  const fetchOpportunities = useCallback(async (queryParams?: OpportunityQueryParams) => {
    setLoading(true);
    setError(null);
    try {
      const activeParams = queryParams || JSON.parse(paramsKey);
      const data = await recoveryApi.getOpportunities(activeParams);
      setCases(data.opportunities || data.items || []);
      setTotal(data.total || 0);
    } catch (err: any) {
      setError(err?.message || 'Failed to load recovery opportunities.');
    } finally {
      setLoading(false);
    }
  }, [paramsKey]);

  useEffect(() => {
    fetchOpportunities();
  }, [fetchOpportunities]);

  return { cases, total, loading, error, refetch: fetchOpportunities };
};

export const useCaseDetails = (caseId?: string) => {
  const [details, setDetails] = useState<RecoveryCaseDetails | null>(null);
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  const [auditTrail, setAuditTrail] = useState<AuditLogItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDetails = useCallback(async () => {
    if (!caseId) return;
    setLoading(true);
    setError(null);
    try {
      const [dRes, tRes, aRes] = await Promise.all([
        recoveryApi.getCaseDetails(caseId),
        recoveryApi.getCaseTimeline(caseId),
        recoveryApi.getCaseAuditTrail(caseId),
      ]);
      setDetails(dRes);
      setTimeline(tRes);
      setAuditTrail(aRes);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to load case details.');
    } finally {
      setLoading(false);
    }
  }, [caseId]);

  useEffect(() => {
    fetchDetails();
  }, [fetchDetails]);

  return { details, timeline, auditTrail, loading, error, refetch: fetchDetails };
};
