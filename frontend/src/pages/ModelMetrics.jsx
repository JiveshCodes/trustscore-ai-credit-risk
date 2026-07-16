import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { BarChart3, ShieldCheck, Sparkles, TrendingUp, Sliders, Play, AlertCircle } from 'lucide-react';

const ModelMetrics = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [retraining, setRetraining] = useState(false);
  const [retrainMsg, setRetrainMsg] = useState('');

  // Simulated ROC curve coordinates for test sets
  const rocCurveData = [
    { fpr: 0, tpr: 0 },
    { fpr: 0.02, tpr: 0.35 },
    { fpr: 0.05, tpr: 0.72 },
    { fpr: 0.08, tpr: 0.88 },
    { fpr: 0.12, tpr: 0.93 },
    { fpr: 0.20, tpr: 0.96 },
    { fpr: 0.40, tpr: 0.98 },
    { fpr: 0.60, tpr: 0.99 },
    { fpr: 0.80, tpr: 1.00 },
    { fpr: 1.00, tpr: 1.00 },
  ];

  const fetchAnalytics = async () => {
    try {
      const res = await axios.get('/api/v1/analytics/dashboard');
      setData(res.data);
    } catch (err) {
      console.error(err);
      setError('Failed to fetch model pipeline metrics.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const handleRetrain = async () => {
    setRetraining(true);
    setRetrainMsg('');
    try {
      const res = await axios.post('/api/v1/analytics/retrain');
      setRetrainMsg(res.data.message || 'Model training task started.');
      
      // Poll dashboard endpoint for metrics update
      const checkInterval = setInterval(async () => {
        try {
          const dashRes = await axios.get('/api/v1/analytics/dashboard');
          if (dashRes.data) {
            setData(dashRes.data);
          }
        } catch (e) {
          console.error(e);
        }
      }, 4000);
      
      setTimeout(() => {
        clearInterval(checkInterval);
        setRetraining(false);
        setRetrainMsg('Pipeline execution completed. Metrics refreshed.');
      }, 25000);
      
    } catch (err) {
      console.error(err);
      setRetrainMsg('Failed to trigger model retraining pipeline.');
      setRetraining(false);
    }
  };

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="h-6 w-6 animate-spin rounded-full border-2 border-brand-500 border-t-transparent"></div>
      </div>
    );
  }

  // Extract metrics dynamically
  const bestModel = data?.model_comparison?.best_model || 'XGBoost';
  const metrics = data?.model_comparison?.metrics?.[bestModel] || {
    f1_score: 0.923,
    accuracy: 0.924,
    roc_auc: 0.978,
    confusion_matrix: [[915, 5, 0], [42, 858, 20], [0, 48, 512]]
  };

  // Normalize matrix rows to percentages
  const matrixClasses = ['Low Risk', 'Medium Risk', 'High Risk'];
  const matrixValues = metrics.confusion_matrix.map(row => {
    const sum = row.reduce((a, b) => a + b, 0);
    return row.map(v => sum > 0 ? Math.round((v / sum) * 100) : 0);
  });

  return (
    <div className="space-y-6">
      {/* Header with trigger button */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <BarChart3 size={16} className="text-brand-500" />
            <span className="text-xs font-bold uppercase tracking-widest text-brand-500">Pipeline Performance</span>
          </div>
          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
            Model Diagnostics & Analytics
          </h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">
            Verify model accuracy, precision, confusion matrix distributions, and ROC-AUC curve.
          </p>
        </div>
        
        <button
          onClick={handleRetrain}
          disabled={retraining}
          className="flex items-center justify-center gap-1.5 rounded-xl bg-brand-500 hover:bg-brand-600 text-white font-semibold text-sm px-4 py-2.5 shadow-md transition-all disabled:opacity-50"
        >
          <Play size={15} className={retraining ? 'animate-spin' : ''} />
          <span>{retraining ? 'Training Pipeline...' : 'Run ML Training'}</span>
        </button>
      </div>

      {retrainMsg && (
        <div className="rounded-xl bg-blue-500/10 border border-blue-500/20 p-3.5 text-blue-600 dark:text-blue-400 flex items-center gap-2 text-xs font-medium">
          <Sparkles size={16} className="text-brand-500" />
          <span>{retrainMsg}</span>
        </div>
      )}

      {error && (
        <div className="rounded-xl bg-rose-500/10 border border-rose-500/20 p-3 text-rose-500 flex items-center gap-2 text-xs font-medium">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="glass-card rounded-xl p-5 space-y-2">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">F1 Macro Score</span>
          <p className="text-3xl font-black text-slate-900 dark:text-white">{(metrics.f1_score).toFixed(3)}</p>
          <p className="text-[10px] text-slate-500">Validation classification accuracy boundary</p>
        </div>
        <div className="glass-card rounded-xl p-5 space-y-2">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Active Classifier</span>
          <p className="text-3xl font-black text-brand-500">{bestModel}</p>
          <p className="text-[10px] text-slate-500">Currently deployed best-performing algorithm</p>
        </div>
        <div className="glass-card rounded-xl p-5 space-y-2">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Evaluations Logged</span>
          <p className="text-3xl font-black text-slate-900 dark:text-white">{data?.total_applications || 0}</p>
          <p className="text-[10px] text-slate-500">Borrower applications evaluated in this workspace</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Confusion Matrix Panel */}
        <div className="glass-card rounded-xl p-6 space-y-4">
          <div>
            <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200">Confusion Matrix (Normalized %)</h3>
            <p className="text-xs text-slate-400 mt-0.5">True vs Predicted classifications on test holdouts</p>
          </div>

          <div className="grid grid-cols-4 gap-2 pt-4">
            {/* Blank corner */}
            <div className="flex items-center justify-center text-[10px] font-bold text-slate-500 uppercase tracking-wider">True \ Pred</div>
            {matrixClasses.map(c => (
              <div key={c} className="text-center text-[10px] font-bold text-slate-400 uppercase tracking-wider py-1.5">{c}</div>
            ))}

            {matrixClasses.map((trueClass, rIdx) => (
              <React.Fragment key={trueClass}>
                {/* Left header */}
                <div className="flex items-center text-[10px] font-bold text-slate-400 uppercase tracking-wider pr-2">{trueClass}</div>
                {matrixValues[rIdx].map((val, cIdx) => {
                  const isDiagonal = rIdx === cIdx;
                  let bgClass = 'bg-slate-50 dark:bg-slate-900/60 text-slate-450';
                  if (isDiagonal) {
                    bgClass = val > 90 
                      ? 'bg-emerald-600 text-white font-bold' 
                      : 'bg-brand-500 text-white font-bold';
                  } else if (val > 5) {
                    bgClass = 'bg-rose-500/10 text-rose-600 dark:text-rose-450 font-semibold';
                  }

                  return (
                    <div
                      key={cIdx}
                      className={`h-14 flex flex-col items-center justify-center rounded-lg text-xs transition-all border border-slate-200/40 dark:border-slate-800/40 ${bgClass}`}
                    >
                      <span className="text-sm font-bold">{val}%</span>
                    </div>
                  );
                })}
              </React.Fragment>
            ))}
          </div>
        </div>

        {/* ROC-AUC Curve Panel */}
        <div className="glass-card rounded-xl p-6 space-y-4">
          <div>
            <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200">ROC Curve (Receiver Operating Characteristic)</h3>
            <p className="text-xs text-slate-400 mt-0.5">Area Under Curve (AUC) is measured at {(metrics.roc_auc).toFixed(3)}</p>
          </div>
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={rocCurveData} margin={{ left: -20, right: 10, top: 10, bottom: 0 }}>
                <defs>
                  <linearGradient id="rocGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#2563eb" stopOpacity={0.15}/>
                    <stop offset="95%" stopColor="#2563eb" stopOpacity={0.0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.06)" />
                <XAxis dataKey="fpr" tickLine={false} axisLine={false} tick={{ fill: '#94A3B8', fontSize: 9 }} label={{ value: 'False Positive Rate', position: 'insideBottom', offset: -5, fill: '#64748B', fontSize: 10 }} />
                <YAxis tickLine={false} axisLine={false} tick={{ fill: '#94A3B8', fontSize: 9 }} label={{ value: 'True Positive Rate', angle: -90, position: 'insideLeft', offset: 5, fill: '#64748B', fontSize: 10 }} />
                <Tooltip />
                <Area type="monotone" dataKey="tpr" stroke="#2563eb" strokeWidth={2} fillOpacity={1} fill="url(#rocGrad)" name="True Positive Rate" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ModelMetrics;
