import React from 'react';
import { getStatusBadgeColor } from '../../utils/status';

interface StatusBadgeProps {
  status: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-md text-xs font-bold border ${getStatusBadgeColor(
        status
      )}`}
    >
      {status}
    </span>
  );
};
