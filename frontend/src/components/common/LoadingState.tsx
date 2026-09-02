import React from 'react';
import { Loader2 } from 'lucide-react';

interface LoadingStateProps {
  message?: string;
}

export const LoadingState: React.FC<LoadingStateProps> = ({ message = 'Loading recovery data...' }) => {
  return (
    <div className="flex flex-col items-center justify-center p-12 text-slate-500 bg-white rounded-xl border border-slate-200 shadow-sm my-4">
      <Loader2 className="w-8 h-8 animate-spin text-sky-600 mb-3" />
      <p className="text-sm font-medium">{message}</p>
    </div>
  );
};
