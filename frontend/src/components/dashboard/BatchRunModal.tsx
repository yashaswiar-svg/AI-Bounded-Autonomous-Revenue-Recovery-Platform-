import React, { useState } from 'react';
import { Modal } from '../common/Modal';
import { Button } from '../common/Button';
import { recoveryApi } from '../../api/recovery';
import { BatchRunResponse } from '../../types';
import { formatCurrency } from '../../utils/currency';
import { Play, CheckCircle2 } from 'lucide-react';

interface BatchRunModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export const BatchRunModal: React.FC<BatchRunModalProps> = ({
  isOpen,
  onClose,
  onSuccess,
}) => {
  const [limit, setLimit] = useState<number>(50);
  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<BatchRunResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleRunBatch = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await recoveryApi.runBatch(limit);
      setResult(res);
      onSuccess();
    } catch (err: any) {
      setError(err?.response?.data?.detail || err?.message || 'Batch execution failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleResetAndClose = () => {
    setResult(null);
    setError(null);
    onClose();
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={handleResetAndClose}
      title={result ? 'Batch Processing Complete' : 'Fix Multiple Payments At Once'}
      maxWidth="md"
    >
      {!result ? (
        <div className="space-y-4">
          <p className="text-xs text-slate-600 leading-relaxed">
            Automatically check, diagnose, and retry multiple failed payments at the same time.
            All actions strictly follow your business safety rules.
          </p>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              How Many Payments to Process (1 – 500)
            </label>
            <input
              type="number"
              min={1}
              max={500}
              value={limit}
              onChange={(e) => setLimit(Math.min(500, Math.max(1, parseInt(e.target.value) || 1)))}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-slate-900"
            />
          </div>

          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-xs text-red-700">
              {error}
            </div>
          )}

          <div className="flex justify-end space-x-2 pt-2 border-t border-slate-100">
            <Button variant="outline" onClick={handleResetAndClose}>
              Cancel
            </Button>
            <Button
              variant="primary"
              loading={loading}
              onClick={handleRunBatch}
              icon={<Play className="w-4 h-4" />}
            >
              Fix {limit} Payments Now
            </Button>
          </div>
        </div>
      ) : (
        <div className="space-y-5">
          <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-xl text-center">
            <CheckCircle2 className="w-10 h-10 text-emerald-600 mx-auto mb-2" />
            <h4 className="text-base font-bold text-slate-900">Batch Recovery Complete!</h4>
            <p className="text-xs text-slate-600 mt-1">
              Successfully processed {result.cases_processed} failed payments.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span className="text-slate-500 block">Payments Processed</span>
              <span className="text-base font-bold text-slate-900">{result.cases_processed}</span>
            </div>
            <div className="p-3 bg-emerald-50 rounded-lg border border-emerald-200">
              <span className="text-emerald-700 block font-medium">Successfully Fixed</span>
              <span className="text-base font-bold text-emerald-800">{result.recovered_cases}</span>
            </div>
            <div className="p-3 bg-amber-50 rounded-lg border border-amber-200">
              <span className="text-amber-700 block font-medium">Sent to Human Review</span>
              <span className="text-base font-bold text-amber-800">{result.escalated_cases}</span>
            </div>
            <div className="p-3 bg-slate-100 rounded-lg border border-slate-300">
              <span className="text-slate-600 block">Stopped</span>
              <span className="text-base font-bold text-slate-800">{result.stopped_cases}</span>
            </div>
          </div>

          <div className="p-4 bg-slate-900 text-white rounded-xl space-y-2 text-xs">
            <div className="flex justify-between">
              <span className="text-slate-400">Total Money at Risk:</span>
              <span className="font-mono font-semibold">{formatCurrency(result.revenue_at_risk)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Actual Money Recovered:</span>
              <span className="font-mono font-bold text-emerald-400">
                {formatCurrency(result.recovered_revenue)}
              </span>
            </div>
            <div className="flex justify-between border-t border-slate-800 pt-2 font-bold">
              <span className="text-slate-300">Success Rate:</span>
              <span className="text-sky-400">{(result.recovery_rate * 100).toFixed(1)}%</span>
            </div>
          </div>

          <div className="flex justify-end">
            <Button variant="primary" onClick={handleResetAndClose}>
              Done
            </Button>
          </div>
        </div>
      )}
    </Modal>
  );
};
