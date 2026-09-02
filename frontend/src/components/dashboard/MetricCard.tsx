import React from 'react';
import { LucideIcon } from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string | number;
  subtext: string;
  icon: LucideIcon;
  colorTheme?: 'red' | 'amber' | 'emerald' | 'sky';
  detailedValue?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  subtext,
  icon: Icon,
  colorTheme = 'sky',
  detailedValue,
}) => {
  const themeStyles = {
    red: {
      border: 'border-red-100',
      iconBg: 'bg-red-50 text-red-600',
    },
    amber: {
      border: 'border-amber-100',
      iconBg: 'bg-amber-50 text-amber-600',
    },
    emerald: {
      border: 'border-emerald-100',
      iconBg: 'bg-emerald-50 text-emerald-600',
    },
    sky: {
      border: 'border-brand-100',
      iconBg: 'bg-brand-50 text-brand-600',
    },
  };

  const style = themeStyles[colorTheme];

  return (
    <div className="p-5 bg-white rounded-2xl border border-brand-100/60 shadow-2xs hover:shadow-md transition-all flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between mb-3">
          <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
            {title}
          </span>
          <div className={`p-3 rounded-xl ${style.iconBg} shadow-2xs`}>
            <Icon className="w-5 h-5" />
          </div>
        </div>

        <div className="flex items-baseline space-x-2">
          <span className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            {value}
          </span>
          {detailedValue && (
            <span className="text-xs text-slate-500 font-medium">
              ({detailedValue})
            </span>
          )}
        </div>
      </div>

      <p className="text-xs text-slate-500 mt-3 pt-3 border-t border-slate-100 leading-snug">
        {subtext}
      </p>
    </div>
  );
};
