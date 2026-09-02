/**
 * Risk badge and Status badge color utilities.
 */

export const getRiskBadgeColor = (risk: string) => {
  switch (risk?.toUpperCase()) {
    case 'HIGH':
      return 'bg-red-50 text-red-700 border-red-200';
    case 'MEDIUM':
      return 'bg-amber-50 text-amber-700 border-amber-200';
    case 'LOW':
      return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    default:
      return 'bg-slate-50 text-slate-700 border-slate-200';
  }
};

export const getStatusBadgeColor = (status: string) => {
  switch (status?.toUpperCase()) {
    case 'RECOVERED':
      return 'bg-emerald-100 text-emerald-800 border-emerald-300';
    case 'OPEN':
      return 'bg-blue-50 text-blue-700 border-blue-200';
    case 'IN_PROGRESS':
      return 'bg-amber-50 text-amber-700 border-amber-200';
    case 'ESCALATED':
      return 'bg-red-100 text-red-800 border-red-300';
    case 'STOPPED':
      return 'bg-slate-100 text-slate-700 border-slate-300';
    default:
      return 'bg-slate-100 text-slate-700 border-slate-200';
  }
};

export const formatActionName = (action?: string) => {
  if (!action) return 'N/A';
  return action
    .replace(/_/g, ' ')
    .toLowerCase()
    .replace(/\b\w/g, (c) => c.toUpperCase());
};
