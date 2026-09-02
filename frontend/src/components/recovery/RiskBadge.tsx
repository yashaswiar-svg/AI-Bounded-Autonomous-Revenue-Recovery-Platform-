import React from 'react';
import { getRiskBadgeColor } from '../../utils/status';

interface RiskBadgeProps {
  risk: string;
}

export const RiskBadge: React.FC<RiskBadgeProps> = ({ risk }) => {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-md text-xs font-bold border ${getRiskBadgeColor(
        risk
      )}`}
    >
      {risk}
    </span>
  );
};
