import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import React from 'react';
import { MetricCard } from './components/dashboard/MetricCard';
import { DollarSign } from 'lucide-react';
import { RiskBadge } from './components/recovery/RiskBadge';
import { StatusBadge } from './components/recovery/StatusBadge';

describe('Frontend UI Component Unit Tests', () => {
  it('renders MetricCard with correct title and value', () => {
    render(
      <MetricCard
        title="Revenue at Risk"
        value="₹24.8L"
        subtext="Total value of eligible failed payments."
        icon={DollarSign}
        colorTheme="red"
      />
    );
    expect(screen.getByText('Revenue at Risk')).toBeDefined();
    expect(screen.getByText('₹24.8L')).toBeDefined();
  });

  it('renders RiskBadge with correct risk styling', () => {
    render(<RiskBadge risk="HIGH" />);
    expect(screen.getByText('HIGH')).toBeDefined();
  });

  it('renders StatusBadge with correct status label', () => {
    render(<StatusBadge status="RECOVERED" />);
    expect(screen.getByText('RECOVERED')).toBeDefined();
  });
});
