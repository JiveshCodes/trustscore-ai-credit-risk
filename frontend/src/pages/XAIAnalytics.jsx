import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts';
import { Brain, HelpCircle, AlertCircle, Sparkles, Sliders, Info } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const XAIAnalytics = () => {
  const { formatCurrency } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // What-if simulator states
  const [simCredit, setSimCredit] = useState(720);
  const [simDti, setSimDti] = useState(0.25);
  const [simIncome, setSimIncome] = useState(65000);
  const [simLoan, setSimLoan] = useState(40000);
  const [simResult, setSimResult] = useState(null);
  const [simLoading, setSimLoading] = useState(false);

  useEffect(() => {
    const fetchXAI = async () => {
      try {
        const res = await axios.get('/api/v1/analytics/dashboard');
        setData(res.data);
      } catch (err) {
        console.error(err);
        setError('Failed to fetch explainable AI analytics.');
      } finally {
        setLoading(false);
      }
    };
    fetchXAI();
  }, []);

  const runSimulation = () => {
    setSimLoading(true);
    // Simulate prediction logic in frontend based on backend heuristic formula for instant feedback
    setTimeout(() => {
      const creditScore = parseFloat(simCredit) || 0;
      const dti = parseFloat(simDti) || 0;
      const income = parseFloat(simIncome) || 0;
      const loanAmt = parseFloat(simLoan) || 0;
      
      let riskScore = (850 - creditScore) * 0.12;
      riskScore += dti * 30;
      const lti = loanAmt / Math.max(1.0, income);
      
      // Apply extreme risk override
      if (lti > 8.0) {
        setSimResult({
          prediction: 'High Risk',
          confidence: 98,
          color: 'text-rose-500 bg-rose-50 dark:bg-rose-950/20 border-rose-200 dark:border-rose-900/30',
          desc: 'Triggered extreme risk limit (Loan amount > 8x annual income).'
        });
      } else {
        riskScore += Math.min(lti * 8, 25);
        let prediction = 'Low Risk';
        let conf = 85;
        let color = 'text-emerald-500 bg-emerald-50 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-900/30';
        
        if (riskScore >= 62) {
          prediction = 'High Risk';
          conf = Math.min(95, 60 + (riskScore - 62) * 0.8);
          color = 'text-rose-500 bg-rose-50 dark:bg-rose-950/20 border-rose-200 dark:border-rose-900/30';
        } else if (riskScore >= 38) {
          prediction = 'Medium Risk';
          conf = 70;
          color = 'text-amber-500 bg-amber-50 dark:bg-amber-950/20 border-amber-200 dark:border-amber-900/30';
        }
        
        setSimResult({
          prediction,
          confidence: Math.round(conf),
          color,
          desc: `Predicted credit standing is ${prediction.toLowerCase()} with a score coefficient of ${riskScore.toFixed(1)}.`
        });
      }
      setSimLoading(false);
    }, 300);
  };

  useEffect(() => {
    runSimulation();
  }, [simCredit, simDti, simIncome, simLoan]);

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="h-6 w-6 animate-spin rounded-full border-2 border-brand-500 border-t-transparent"></div>
      </div>
    );
  }

  const importanceData = Object.entries(data?.global_importance || {})
    .map(([key, val]) => ({
      name: key
        .replace(/_([A-Z])/g, ': $1')   // e.g. employment_type_Unemployed → employment_type: Unemployed
        .replace(/_/g, ' ')
        .replace(/\b\w/g, c => c.toUpperCase()),
      importance: parseFloat(val.toFixed(4))
    }))
    .slice(0, 8);

  return (
    <div className="space-y-6">
      {error && (
        <div className="flex items-center gap-2.5 rounded-xl bg-rose-500/10 border border-rose-500/20 p-4 text-xs text-rose-600 dark:text-rose-400">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}
      {/* Header */}
      <div>
        <div className="flex items-center gap-2 mb-1">
          <Brain size={16} className="text-brand-500" />
          <span className="text-xs font-bold uppercase tracking-widest text-brand-500">Explainability Sandbox</span>
        </div>
        <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
          Explainable AI (XAI) Dashboard
        </h1>
        <p className="text-slate-500 dark:text-slate-400 mt-1">
          Interpret model variables, simulate borrower variables, and audit SHAP attribution weights.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Global SHAP Panel */}
        <div className="glass-card rounded-xl p-6 lg:col-span-2 space-y-4">
          <div>
            <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200">Global Feature Attribution Model</h3>
            <p className="text-xs text-slate-400 mt-0.5">Aggregated feature contribution scores across validation cohorts</p>
          </div>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={importanceData} layout="vertical" margin={{ left: 15, right: 15 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="rgba(148,163,184,0.08)" />
                <XAxis type="number" tickLine={false} axisLine={false} tick={{ fill: '#94A3B8', fontSize: 10 }} />
                <YAxis dataKey="name" type="category" tickLine={false} axisLine={false} tick={{ fill: '#64748B', fontSize: 10, fontWeight: 'bold' }} width={120} />
                <Tooltip cursor={{ fill: 'rgba(148,163,184,0.04)' }} />
                <Bar dataKey="importance" fill="#2563eb" radius={[0, 4, 4, 0]} barSize={12} name="SHAP Value" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Explainability explanation card */}
        <div className="glass-card rounded-xl p-6 space-y-4 flex flex-col justify-between">
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-brand-500">
              <Info size={18} />
              <h4 className="text-xs font-bold uppercase tracking-wider">Understanding SHAP</h4>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              SHAP (SHapley Additive exPlanations) values measure the impact of each feature on the model's output. It assigns each feature an importance score representing how much that parameter pushed the credit score relative to the average base value.
            </p>
            <div className="space-y-2 pt-2">
              <div className="flex items-start gap-2.5 text-[11px]">
                <span className="h-2 w-2 rounded-full bg-rose-500 shrink-0 mt-1" />
                <span className="text-slate-400"><strong className="text-slate-350">Risk Elevating (Red):</strong> Pushes the probability of default higher (e.g. insufficient income, excessive loan request).</span>
              </div>
              <div className="flex items-start gap-2.5 text-[11px]">
                <span className="h-2 w-2 rounded-full bg-emerald-500 shrink-0 mt-1" />
                <span className="text-slate-400"><strong className="text-slate-350">Risk Mitigating (Green):</strong> Decreases the probability of default (e.g. high credit scores, long employment histories).</span>
              </div>
            </div>
          </div>
          <div className="rounded-lg bg-slate-50 dark:bg-slate-950 p-3 border border-slate-200/60 dark:border-slate-800 text-[10px] text-slate-450 leading-relaxed">
            All attributions are calculated dynamically using the active XGBoost classifier pipeline.
          </div>
        </div>
      </div>

      {/* Interactive Simulator Card */}
      <div className="glass-card rounded-xl p-6 space-y-6">
        <div>
          <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
            <Sliders size={16} className="text-indigo-400" />
            What-If Risk Attribution Simulator
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">Modulate applicant parameters to simulate live credit risk decisions instantly.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {/* Credit Score Slider */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs font-semibold text-slate-400">
              <span>Credit Score</span>
              <span className="text-brand-500 font-bold">{simCredit}</span>
            </div>
            <input
              type="range"
              min="300"
              max="850"
              value={simCredit}
              onChange={(e) => setSimCredit(parseInt(e.target.value))}
              className="w-full h-1 bg-slate-200 dark:bg-slate-800 rounded-lg appearance-none cursor-pointer accent-brand-500"
            />
          </div>

          {/* DTI Slider */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs font-semibold text-slate-400">
              <span>Debt-to-Income (DTI)</span>
              <span className="text-brand-500 font-bold">{(simDti * 100).toFixed(0)}%</span>
            </div>
            <input
              type="range"
              min="0.05"
              max="0.95"
              step="0.01"
              value={simDti}
              onChange={(e) => setSimDti(parseFloat(e.target.value))}
              className="w-full h-1 bg-slate-200 dark:bg-slate-800 rounded-lg appearance-none cursor-pointer accent-brand-500"
            />
          </div>

          {/* Annual Income Input */}
          <div className="space-y-2">
            <label className="text-xs font-semibold text-slate-400 block">Annual Income ({formatCurrency(1).charAt(0)})</label>
            <input
              type="number"
              value={simIncome}
              onChange={(e) => setSimIncome(e.target.value)}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 px-3 py-1.5 rounded-lg text-xs outline-none focus:border-brand-500 text-slate-800 dark:text-white"
            />
          </div>

          {/* Loan Amount Input */}
          <div className="space-y-2">
            <label className="text-xs font-semibold text-slate-400 block">Requested Loan ({formatCurrency(1).charAt(0)})</label>
            <input
              type="number"
              value={simLoan}
              onChange={(e) => setSimLoan(e.target.value)}
              className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 px-3 py-1.5 rounded-lg text-xs outline-none focus:border-brand-500 text-slate-800 dark:text-white"
            />
          </div>
        </div>

        {/* Simulation Output Area */}
        {simResult && (
          <div className={`rounded-xl border p-5 flex flex-col sm:flex-row items-center justify-between gap-4 transition-all ${simResult.color}`}>
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider block opacity-70">Simulation Output</span>
              <h4 className="text-xl font-black mt-0.5 uppercase tracking-wide">{simResult.prediction}</h4>
              <p className="text-xs mt-1 text-slate-500 dark:text-slate-400">
                {simResult.desc}
              </p>
            </div>
            <div className="text-center sm:text-right">
              <span className="text-[10px] font-bold uppercase tracking-wider block opacity-70">Model Confidence</span>
              <p className="text-2xl font-black mt-0.5">{simResult.confidence}%</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default XAIAnalytics;
