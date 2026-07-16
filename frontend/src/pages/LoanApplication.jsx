import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { useForm } from 'react-hook-form';
import { 
  FilePlus, ShieldCheck, HelpCircle, ArrowRight, Download, 
  AlertTriangle, RefreshCw, Sparkles, Brain, Landmark, Sliders, 
  Upload, FileSpreadsheet, CheckCircle, Zap, AlertCircle, TrendingUp 
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const LoanApplication = () => {
  const { formatCurrency } = useAuth();
  const [activeTab, setActiveTab] = useState('underwrite'); // 'underwrite' | 'batch'
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [schema, setSchema] = useState(null);
  
  // Prediction result & live simulator state
  const [result, setResult] = useState(null);
  const [simulating, setSimulating] = useState(false);
  const [simState, setSimState] = useState({
    loan_amount: 25000,
    loan_duration_months: 24,
    debt_to_income_ratio: 0.35,
    credit_score: 680,
    annual_income: 65000
  });

  // Batch CSV Studio State
  const [batchFile, setBatchFile] = useState(null);
  const [batchLoading, setBatchLoading] = useState(false);
  const [batchResult, setBatchResult] = useState(null);
  const [batchError, setBatchError] = useState('');

  const { register, handleSubmit, setValue, formState: { errors } } = useForm({
    defaultValues: {
      customer_id: '',
      loan_amount: '',
      loan_duration_months: '12',
      loan_purpose: 'Debt Consolidation'
    }
  });

  const fetchCustomers = async () => {
    try {
      const res = await axios.get('/api/v1/customers');
      setCustomers(res.data);
    } catch (err) {
      console.error(err);
      setError('Failed to fetch customer profile records.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const fetchSchemaAndCustomers = async () => {
      try {
        const schemaRes = await axios.get('/api/v1/schema');
        setSchema(schemaRes.data);
      } catch (err) {
        console.error('Failed to load schema', err);
      }
      fetchCustomers();
    };
    fetchSchemaAndCustomers();
  }, []);

  const onSubmit = async (formData) => {
    setSubmitting(true);
    setError('');
    setResult(null);

    const selectedCustomer = customers.find(c => c.id === parseInt(formData.customer_id));
    if (!selectedCustomer) {
      setError('Selected applicant profile no longer exists.');
      setSubmitting(false);
      return;
    }

    try {
      const baseFields = ["customer_id", "loan_amount", "loan_duration_months", "loan_purpose"];
      const payload = {
        customer_id: parseInt(formData.customer_id, 10) || 0,
        loan_amount: parseFloat(formData.loan_amount) || 0,
        loan_duration_months: parseInt(formData.loan_duration_months, 10) || 12,
        loan_purpose: formData.loan_purpose,
        additional_features: {}
      };

      Object.keys(formData).forEach(key => {
        if (!baseFields.includes(key)) {
          const numFeature = schema?.features?.numerical?.find(f => f.name === key);
          if (numFeature) {
            payload.additional_features[key] = numFeature.type === 'int' ? (parseInt(formData[key], 10) || 0) : (parseFloat(formData[key]) || 0);
          } else {
            payload.additional_features[key] = formData[key];
          }
        }
      });

      const res = await axios.post('/api/v1/predictions/evaluate', payload);
      let activeRecord = res.data;
      setResult(activeRecord);

      // Initialize live simulator sliders to match evaluated applicant
      setSimState({
        loan_amount: activeRecord.loan_amount || 25000,
        loan_duration_months: activeRecord.loan_duration_months || 24,
        debt_to_income_ratio: selectedCustomer.debt_to_income_ratio || 0.35,
        credit_score: selectedCustomer.credit_score || 680,
        annual_income: selectedCustomer.annual_income || 65000
      });

      if (activeRecord.prediction === 'Pending') {
        const pollInterval = setInterval(async () => {
          try {
            const detailRes = await axios.get(`/api/v1/predictions/${activeRecord.id}`);
            if (detailRes.data.prediction !== 'Pending') {
              clearInterval(pollInterval);
              setResult(detailRes.data);
              setSubmitting(false);
            }
          } catch (pollErr) {
            console.error('Error polling prediction status:', pollErr);
            clearInterval(pollInterval);
            setSubmitting(false);
          }
        }, 1000);
      } else {
        setSubmitting(false);
      }
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || 'Risk model evaluation failed. Try again.');
      setSubmitting(false);
    }
  };

  // Real-Time Simulator call
  const triggerSimulation = async (updatedState) => {
    setSimState(updatedState);
    setSimulating(true);
    try {
      const payload = {
        loan_amount: parseFloat(updatedState.loan_amount),
        loan_duration_months: parseInt(updatedState.loan_duration_months),
        loan_purpose: result ? result.loan_purpose : "Debt Consolidation",
        debt_to_income_ratio: parseFloat(updatedState.debt_to_income_ratio),
        credit_score: parseInt(updatedState.credit_score),
        annual_income: parseFloat(updatedState.annual_income)
      };
      const res = await axios.post('/api/v1/predictions/simulate', payload);
      if (result) {
        setResult({
          ...result,
          prediction: res.data.prediction,
          probability_low: res.data.probability_low,
          probability_medium: res.data.probability_medium,
          probability_high: res.data.probability_high,
          shap_explanation: res.data.shap_explanation,
          counterfactual_recommendations: res.data.counterfactual_recommendations
        });
      }
    } catch (err) {
      console.error('Simulation update error:', err);
    } finally {
      setSimulating(false);
    }
  };

  const handleApplyAIRecommendation = (rec) => {
    const updated = { ...simState };
    if (rec.target_feature === 'debt_to_income_ratio') {
      updated.debt_to_income_ratio = rec.recommended_value;
    } else if (rec.target_feature === 'loan_amount') {
      updated.loan_amount = rec.recommended_value;
    } else if (rec.target_feature === 'loan_duration_months') {
      updated.loan_duration_months = rec.recommended_value;
    }
    triggerSimulation(updated);
  };

  const handleDownloadPDF = async () => {
    if (!result || !result.id) return;
    try {
      const selectedCustomer = customers.find(c => c.id === parseInt(result.customer_id));
      const customerName = selectedCustomer ? selectedCustomer.name : 'evaluation';
      const res = await axios.get(`/api/v1/reports/${result.id}/pdf`, { responseType: 'blob' });
      const blob = new Blob([res.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `credit_report_${customerName.toLowerCase().replace(/\s+/g, '_')}_${result.id}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.parentNode.removeChild(link);
    } catch (err) {
      console.error(err);
      alert('Failed to generate and download PDF report.');
    }
  };

  // Batch CSV Handlers
  const handleDownloadSampleCSV = async () => {
    try {
      const res = await axios.get('/api/v1/predictions/batch-sample-csv', { responseType: 'blob' });
      const blob = new Blob([res.data], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'sample_batch_credit_applicants.csv');
      document.body.appendChild(link);
      link.click();
      link.parentNode.removeChild(link);
    } catch (err) {
      console.error(err);
      alert('Failed to download sample CSV template.');
    }
  };

  const handleBatchUpload = async () => {
    if (!batchFile) return;
    setBatchLoading(true);
    setBatchError('');
    setBatchResult(null);

    const formData = new FormData();
    formData.append('file', batchFile);

    try {
      const res = await axios.post('/api/v1/predictions/batch-upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setBatchResult(res.data);
    } catch (err) {
      console.error(err);
      setBatchError(err.response?.data?.detail || 'Batch CSV scoring failed. Please verify format.');
    } finally {
      setBatchLoading(false);
    }
  };

  const handleExportBatchCSV = () => {
    if (!batchResult || !batchResult.rows) return;
    const header = ["Applicant ID", "Name", "Loan Amount", "Risk Prediction", "Low Risk Prob", "Medium Risk Prob", "High Risk Prob", "Top Risk Driver"];
    const lines = [header.join(",")];
    batchResult.rows.forEach(r => {
      lines.push([
        `"${r.applicant_id}"`,
        `"${r.name}"`,
        r.loan_amount,
        `"${r.prediction}"`,
        r.probability_low,
        r.probability_medium,
        r.probability_high,
        `"${r.top_driver}"`
      ].join(","));
    });
    const blob = new Blob([lines.join("\r\n")], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'batch_scored_results.csv');
    document.body.appendChild(link);
    link.click();
    link.parentNode.removeChild(link);
  };

  const generateWaterfallSteps = () => {
    if (!result || !result.shap_explanation) return [];
    const baseVal = result.shap_explanation.base_value || 0.33;
    let cumulative = baseVal;
    const steps = [];

    steps.push({
      label: 'Model Global Prior (Base)',
      value: baseVal,
      cumulative: baseVal,
      percent: baseVal * 100,
      type: 'base'
    });

    (result.shap_explanation.positive_factors || []).forEach(f => {
      const prev = cumulative;
      cumulative += f.shap_value;
      steps.push({
        label: f.display_name || f.feature,
        value: f.shap_value,
        cumulative,
        start: prev,
        type: 'positive'
      });
    });

    (result.shap_explanation.negative_factors || []).forEach(f => {
      const prev = cumulative;
      cumulative += f.shap_value;
      steps.push({
        label: f.display_name || f.feature,
        value: f.shap_value,
        cumulative,
        start: prev,
        type: 'negative'
      });
    });

    steps.push({
      label: 'Decision Output Probability',
      value: cumulative,
      cumulative,
      percent: cumulative * 100,
      type: 'final'
    });

    return steps;
  };

  const waterfallSteps = generateWaterfallSteps();

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header with Mode Toggle */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-7 rounded-3xl bg-gradient-to-r from-indigo-100/90 via-purple-100/80 to-pink-100/80 dark:from-slate-900/90 dark:via-indigo-950/40 dark:to-purple-950/40 border border-indigo-200/80 dark:border-white/10 backdrop-blur-xl shadow-[0_10px_30px_rgba(99,102,241,0.12)]">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-black uppercase tracking-widest bg-gradient-to-r from-brand-500/15 via-purple-500/15 to-pink-500/15 text-brand-600 dark:text-brand-400 border border-brand-500/30">
              <Landmark size={14} className="text-brand-500 animate-bounce-slow" />
              AI Underwriting Studio
            </span>
          </div>
          <h1 className="text-3xl font-black tracking-tight bg-gradient-to-r from-slate-900 via-brand-600 to-purple-600 dark:from-white dark:via-brand-300 dark:to-purple-300 bg-clip-text text-transparent">
            Underwrite & Simulate Credit Risk
          </h1>
          <p className="text-sm font-medium text-slate-600 dark:text-slate-300 mt-1 max-w-2xl">
            Experience state-of-the-art AI credit risk scoring with live SHAP explainability, counterfactual recommendations, and multi-scenario underwriting.
          </p>
        </div>

        {/* Tab Switcher */}
        <div className="flex items-center bg-white/90 dark:bg-slate-950/80 p-1.5 rounded-2xl border border-indigo-200/80 dark:border-slate-800 shadow-sm self-start sm:self-auto">
          <button
            onClick={() => setActiveTab('underwrite')}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-extrabold transition-all duration-200 ${
              activeTab === 'underwrite'
                ? 'bg-gradient-to-r from-brand-600 via-indigo-600 to-purple-600 text-white shadow-lg shadow-brand-500/25 scale-102'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-900/60'
            }`}
          >
            <Sliders size={14} />
            <span>Underwrite & Simulator</span>
          </button>
          <button
            onClick={() => setActiveTab('batch')}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-extrabold transition-all duration-200 ${
              activeTab === 'batch'
                ? 'bg-gradient-to-r from-brand-600 via-indigo-600 to-purple-600 text-white shadow-lg shadow-brand-500/25 scale-102'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-900/60'
            }`}
          >
            <FileSpreadsheet size={14} />
            <span>Batch CSV Studio</span>
          </button>
        </div>
      </div>

      {activeTab === 'underwrite' ? (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* Input Form Column */}
          <div className="card-blue rounded-3xl p-7 lg:col-span-5 space-y-6 border-t-4 border-t-blue-500 relative overflow-hidden transition-all">
            {/* Ambient inner glow */}
            <div className="absolute top-0 right-0 w-48 h-48 bg-gradient-to-bl from-brand-500/10 via-purple-500/10 to-transparent rounded-full blur-2xl pointer-events-none" />

            <div className="relative z-10">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-black text-slate-900 dark:text-white tracking-tight flex items-center gap-2">
                  <span className="h-2.5 w-2.5 rounded-full bg-gradient-to-tr from-brand-500 to-purple-500 shadow-sm shadow-brand-500/50" />
                  Application Parameters
                </h3>
                <span className="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-brand-500/10 text-brand-600 dark:text-brand-400 border border-brand-500/20">
                  Live Engine
                </span>
              </div>
              <p className="text-xs font-medium text-slate-500 dark:text-slate-400 mt-1">Select client profile and configure borrowing variables below</p>
            </div>

            {error && (
              <div className="flex items-center gap-3 rounded-2xl bg-rose-500/15 border border-rose-500/30 p-4 text-xs font-bold text-rose-600 dark:text-rose-400 shadow-sm animate-shake">
                <AlertCircle size={18} className="flex-shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5 relative z-10">
              <div>
                <label className="block text-[11px] font-extrabold text-slate-600 dark:text-slate-300 uppercase tracking-wider mb-2">
                  Select Applicant Profile
                </label>
                <select
                  {...register('customer_id', { required: 'Please select a customer' })}
                  className="w-full bg-white/90 dark:bg-slate-900/90 border border-slate-200/80 dark:border-slate-800 rounded-2xl px-4 py-3 text-xs font-extrabold outline-none focus:border-brand-500 focus:ring-4 focus:ring-brand-500/20 text-slate-900 dark:text-slate-100 transition-all shadow-sm cursor-pointer"
                >
                  <option value="">-- Select Client Account --</option>
                  {customers.map((c) => (
                    <option key={c.id} value={c.id} className="bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 font-bold py-1">
                      {c.name} (Credit: {c.credit_score}, DTI: {(c.debt_to_income_ratio * 100).toFixed(0)}%, Inc: {formatCurrency(c.annual_income)})
                    </option>
                  ))}
                </select>
              </div>

              {schema && (
                <div className="space-y-4 pt-2 border-t border-slate-200/60 dark:border-slate-800/60">
                  {[
                    ...schema.features.numerical.filter(f => f.belongs_to === 'loan'),
                    ...schema.features.categorical.filter(f => f.belongs_to === 'loan')
                  ].map((feature) => {
                    const isCategorical = 'options' in feature;
                    return (
                      <div key={feature.name}>
                        <label className="block text-[11px] font-extrabold text-slate-600 dark:text-slate-300 uppercase tracking-wider mb-1.5">
                          {feature.label}
                        </label>
                        {isCategorical ? (
                          <select
                            {...register(feature.name)}
                            className="w-full bg-white/90 dark:bg-slate-900/90 border border-slate-200/80 dark:border-slate-800 rounded-2xl px-4 py-3 text-xs font-extrabold outline-none focus:border-brand-500 focus:ring-4 focus:ring-brand-500/20 text-slate-900 dark:text-slate-100 transition-all shadow-sm cursor-pointer"
                          >
                            {feature.options.map(opt => (
                              <option key={opt} value={opt} className="bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 font-bold">{opt}</option>
                            ))}
                          </select>
                        ) : (
                          <input
                            type="number"
                            step={feature.type === 'float' ? '0.01' : '1'}
                            placeholder={`Enter ${feature.label.toLowerCase()}`}
                            {...register(feature.name, { required: `Enter ${feature.label.toLowerCase()}` })}
                            className="w-full bg-white/90 dark:bg-slate-900/90 border border-slate-200/80 dark:border-slate-800 rounded-2xl px-4 py-3 text-xs font-extrabold outline-none focus:border-brand-500 focus:ring-4 focus:ring-brand-500/20 text-slate-900 dark:text-slate-100 transition-all shadow-sm"
                          />
                        )}
                      </div>
                    );
                  })}
                </div>
              )}

              <button
                type="submit"
                disabled={submitting}
                className="flex w-full items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-brand-600 via-indigo-600 to-purple-600 hover:from-brand-500 hover:to-purple-500 text-white font-black py-3.5 text-xs tracking-wider uppercase transition-all duration-200 shadow-lg shadow-brand-500/30 hover:shadow-brand-500/50 hover:scale-[1.01] active:scale-[0.99] disabled:opacity-50 mt-6"
              >
                {submitting ? (
                  <div className="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
                ) : (
                  <>
                    <span>Evaluate & Underwrite Risk</span>
                    <ArrowRight size={16} />
                  </>
                )}
              </button>
            </form>
          </div>

          {/* Output & Live Simulator Column */}
          <div className="lg:col-span-7 space-y-6">
            {result ? (
              <div className="space-y-6">
                {/* Status Ribbon & PDF */}
                <div className="card-purple rounded-3xl p-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-t-4 border-t-purple-500 transition-all">
                  <div>
                    <span className="text-[9px] font-bold uppercase tracking-wider text-slate-400">Risk Assessment Standing</span>
                    <h3 className="text-2xl font-black uppercase text-slate-800 dark:text-white mt-0.5">{result.prediction}</h3>
                    <p className="text-[10px] text-slate-500 mt-1">
                      Probability distribution: Low ({(result.probability_low * 100).toFixed(0)}%), Med ({(result.probability_medium * 100).toFixed(0)}%), High ({(result.probability_high * 100).toFixed(0)}%)
                    </p>
                  </div>
                  <button
                    onClick={handleDownloadPDF}
                    className="flex items-center justify-center gap-1.5 rounded-lg border border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-900 text-xs font-semibold px-3 py-2 transition-all self-start sm:self-auto"
                  >
                    <Download size={13} />
                    <span>Download PDF Report</span>
                  </button>
                </div>

                {/* AI Counterfactual Action Recommendations Panel */}
                {result.counterfactual_recommendations && result.counterfactual_recommendations.length > 0 && (
                  <div className="card-amber rounded-2xl p-6 space-y-4 border-l-4 border-l-amber-500 transition-all">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
                          <Sparkles size={16} className="text-brand-500" />
                          AI Actionable Counterfactual Recommendations
                        </h3>
                        <p className="text-xs text-slate-400 mt-0.5">
                          Mathematical steps to upgrade borrower approval confidence or lower risk tier
                        </p>
                      </div>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      {result.counterfactual_recommendations.map((rec, idx) => (
                        <div key={idx} className="bg-slate-50 dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-lg p-4 flex flex-col justify-between">
                          <div>
                            <div className="flex items-center justify-between mb-1">
                              <span className="text-xs font-extrabold text-slate-800 dark:text-white">{rec.title}</span>
                              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-500">
                                ➔ {rec.new_prediction}
                              </span>
                            </div>
                            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">
                              {rec.description}
                            </p>
                          </div>

                          <button
                            onClick={() => handleApplyAIRecommendation(rec)}
                            className="mt-3 flex items-center justify-center gap-1.5 w-full rounded-md bg-brand-500/10 hover:bg-brand-500 text-brand-600 dark:text-brand-400 hover:text-white text-xs font-bold py-2 transition-all"
                          >
                            <Zap size={13} />
                            <span>Apply AI Fix to Live Simulator</span>
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Interactive Real-Time Scenario Sliders */}
                <div className="card-emerald rounded-2xl p-6 space-y-5 transition-all">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
                        <Sliders size={16} className="text-brand-500" />
                        Live Interactive Scenario Simulator
                      </h3>
                      <p className="text-xs text-slate-400 mt-0.5">
                        Drag sliders to observe real-time SHAP attribution & probability shifts
                      </p>
                    </div>
                    {simulating && (
                      <span className="text-xs text-brand-500 font-bold flex items-center gap-1 animate-pulse">
                        <RefreshCw size={12} className="animate-spin" /> Recalculating...
                      </span>
                    )}
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <div className="flex justify-between text-xs mb-1 font-semibold">
                        <span className="text-slate-600 dark:text-slate-400">Loan Amount</span>
                        <span className="text-slate-900 dark:text-white font-bold">${simState.loan_amount.toLocaleString()}</span>
                      </div>
                      <input
                        type="range"
                        min="2000"
                        max="100000"
                        step="1000"
                        value={simState.loan_amount}
                        onChange={(e) => triggerSimulation({ ...simState, loan_amount: parseFloat(e.target.value) })}
                        className="w-full accent-brand-500 h-1.5 bg-slate-200 dark:bg-slate-800 rounded-lg cursor-pointer"
                      />
                    </div>

                    <div>
                      <div className="flex justify-between text-xs mb-1 font-semibold">
                        <span className="text-slate-600 dark:text-slate-400">Debt-to-Income (DTI)</span>
                        <span className="text-slate-900 dark:text-white font-bold">{(simState.debt_to_income_ratio * 100).toFixed(0)}%</span>
                      </div>
                      <input
                        type="range"
                        min="0.05"
                        max="0.75"
                        step="0.02"
                        value={simState.debt_to_income_ratio}
                        onChange={(e) => triggerSimulation({ ...simState, debt_to_income_ratio: parseFloat(e.target.value) })}
                        className="w-full accent-brand-500 h-1.5 bg-slate-200 dark:bg-slate-800 rounded-lg cursor-pointer"
                      />
                    </div>

                    <div>
                      <div className="flex justify-between text-xs mb-1 font-semibold">
                        <span className="text-slate-600 dark:text-slate-400">Repayment Term</span>
                        <span className="text-slate-900 dark:text-white font-bold">{simState.loan_duration_months} Months</span>
                      </div>
                      <input
                        type="range"
                        min="6"
                        max="60"
                        step="6"
                        value={simState.loan_duration_months}
                        onChange={(e) => triggerSimulation({ ...simState, loan_duration_months: parseInt(e.target.value) })}
                        className="w-full accent-brand-500 h-1.5 bg-slate-200 dark:bg-slate-800 rounded-lg cursor-pointer"
                      />
                    </div>

                    <div>
                      <div className="flex justify-between text-xs mb-1 font-semibold">
                        <span className="text-slate-600 dark:text-slate-400">Credit Score</span>
                        <span className="text-slate-900 dark:text-white font-bold">{simState.credit_score}</span>
                      </div>
                      <input
                        type="range"
                        min="500"
                        max="850"
                        step="10"
                        value={simState.credit_score}
                        onChange={(e) => triggerSimulation({ ...simState, credit_score: parseInt(e.target.value) })}
                        className="w-full accent-brand-500 h-1.5 bg-slate-200 dark:bg-slate-800 rounded-lg cursor-pointer"
                      />
                    </div>
                  </div>
                </div>

                {/* Local SHAP Waterfall Attribution */}
                <div className="card-blue rounded-2xl p-6 space-y-5 transition-all">
                  <div>
                    <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
                      <Brain size={16} className="text-brand-500" />
                      Local SHAP Waterfall Attribution (Risk Drivers)
                    </h3>
                    <p className="text-xs text-slate-400 mt-0.5">Trace how borrower parameters deviate predictions from prior expectation scores</p>
                  </div>

                  <div className="space-y-3.5">
                    {waterfallSteps.map((step, idx) => {
                      const isBase = step.type === 'base';
                      const isFinal = step.type === 'final';
                      const val = step.value;
                      
                      let badgeClass = 'text-slate-500 font-bold';
                      let barColor = 'bg-slate-400 dark:bg-slate-650';
                      if (step.type === 'positive') {
                        badgeClass = 'text-rose-500 font-bold';
                        barColor = 'bg-rose-500';
                      } else if (step.type === 'negative') {
                        badgeClass = 'text-emerald-500 font-bold';
                        barColor = 'bg-emerald-500';
                      } else if (isFinal) {
                        badgeClass = 'text-brand-500 font-black';
                        barColor = 'bg-brand-500';
                      }

                      const displayVal = isBase || isFinal ? step.percent : Math.abs(val) * 100;
                      const displayWidth = Math.min(100, Math.max(1.5, displayVal));

                      return (
                        <div key={idx} className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
                          <div className="w-full sm:w-1/3 text-slate-650 dark:text-slate-400 font-medium truncate">
                            {step.label}
                          </div>
                          <div className="flex-1 flex items-center gap-2 max-w-md">
                            <div className="flex-1 h-2.5 bg-slate-100 dark:bg-slate-900 rounded-full overflow-hidden flex items-center relative">
                              <div 
                                className={`h-full ${barColor} rounded-full`}
                                style={{ 
                                  width: `${displayWidth}%`,
                                  marginLeft: step.type === 'negative' ? 'auto' : '0' 
                                }}
                              />
                            </div>
                            <span className={`text-[10px] w-12 text-right ${badgeClass}`}>
                              {isBase || isFinal 
                                ? `${step.percent.toFixed(0)}%` 
                                : `${val >= 0 ? '+' : ''}${val.toFixed(3)}`
                              }
                            </span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center min-h-[40vh] border-2 border-dashed border-slate-200 dark:border-slate-800 rounded-xl text-slate-400 p-8 text-center bg-white dark:bg-slate-900">
                <Landmark size={48} className="text-slate-350 dark:text-slate-700 mb-3" />
                <h3 className="font-bold text-slate-700 dark:text-slate-300">Awaiting Risk Scoring Input</h3>
                <p className="text-xs max-w-sm mt-1 text-slate-400">
                  Select a borrower account and evaluate credit risk to launch the interactive simulator & SHAP engine.
                </p>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* BATCH CSV STUDIO TAB */
        <div className="space-y-6">
          <div className="card-purple rounded-2xl p-6 space-y-6 transition-all">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h3 className="text-base font-bold text-slate-800 dark:text-white flex items-center gap-2">
                  <Upload size={18} className="text-brand-500" />
                  Batch Applicant Scoring & CSV Export
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">
                  Upload a CSV file containing multiple applicant rows to compute risk predictions and top drivers instantly.
                </p>
              </div>
              <button
                onClick={handleDownloadSampleCSV}
                className="flex items-center gap-2 px-4 py-2 rounded-lg border border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-900 text-xs font-bold transition-all"
              >
                <Download size={14} />
                <span>Download Sample Template CSV</span>
              </button>
            </div>

            {batchError && (
              <div className="flex items-center gap-2 rounded-lg bg-rose-500/10 border border-rose-500/20 p-3 text-xs text-rose-600">
                <AlertCircle size={16} />
                <span>{batchError}</span>
              </div>
            )}

            {/* Upload Zone */}
            <div className="border-2 border-dashed border-slate-300 dark:border-slate-800 rounded-xl p-8 text-center bg-slate-50/50 dark:bg-slate-900/50 flex flex-col items-center justify-center">
              <FileSpreadsheet size={40} className="text-brand-500 mb-3" />
              <p className="text-sm font-bold text-slate-800 dark:text-slate-200">
                Select or drag your applicant CSV file
              </p>
              <p className="text-xs text-slate-400 mt-1 max-w-md">
                CSV should include age, annual_income, credit_score, debt_to_income_ratio, and loan_amount columns.
              </p>
              
              <div className="mt-4 flex items-center gap-3">
                <label className="cursor-pointer bg-brand-600 hover:bg-brand-550 text-white text-xs font-bold px-4 py-2.5 rounded-lg transition-all shadow-sm">
                  <span>Browse CSV File</span>
                  <input
                    type="file"
                    accept=".csv"
                    className="hidden"
                    onChange={(e) => setBatchFile(e.target.files[0])}
                  />
                </label>
                {batchFile && (
                  <span className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                    Selected: {batchFile.name}
                  </span>
                )}
              </div>

              {batchFile && (
                <button
                  onClick={handleBatchUpload}
                  disabled={batchLoading}
                  className="mt-4 flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-550 text-white text-xs font-bold px-6 py-2.5 rounded-lg transition-all shadow-sm disabled:opacity-50"
                >
                  {batchLoading ? (
                    <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
                  ) : (
                    <>
                      <Zap size={14} />
                      <span>Run Batch Risk Scoring</span>
                    </>
                  )}
                </button>
              )}
            </div>

            {/* Batch Results Summary & Table */}
            {batchResult && (
              <div className="space-y-6 pt-4 border-t border-slate-200 dark:border-slate-800">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 flex-1">
                    <div className="bg-slate-50 dark:bg-slate-900 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800">
                      <span className="text-[10px] uppercase font-bold text-slate-400">Total Scored</span>
                      <p className="text-xl font-extrabold text-slate-900 dark:text-white mt-1">{batchResult.total_processed}</p>
                    </div>
                    <div className="bg-emerald-500/10 p-3.5 rounded-xl border border-emerald-500/20">
                      <span className="text-[10px] uppercase font-bold text-emerald-600 dark:text-emerald-400">Low Risk (Approved)</span>
                      <p className="text-xl font-extrabold text-emerald-600 dark:text-emerald-400 mt-1">{batchResult.low_risk_count}</p>
                    </div>
                    <div className="bg-amber-500/10 p-3.5 rounded-xl border border-amber-500/20">
                      <span className="text-[10px] uppercase font-bold text-amber-600 dark:text-amber-400">Medium Risk</span>
                      <p className="text-xl font-extrabold text-amber-600 dark:text-amber-400 mt-1">{batchResult.medium_risk_count}</p>
                    </div>
                    <div className="bg-rose-500/10 p-3.5 rounded-xl border border-rose-500/20">
                      <span className="text-[10px] uppercase font-bold text-rose-600 dark:text-rose-400">High Risk</span>
                      <p className="text-xl font-extrabold text-rose-600 dark:text-rose-400 mt-1">{batchResult.high_risk_count}</p>
                    </div>
                  </div>

                  <button
                    onClick={handleExportBatchCSV}
                    className="flex items-center justify-center gap-2 bg-brand-600 hover:bg-brand-550 text-white text-xs font-bold px-5 py-3 rounded-lg transition-all shadow-sm"
                  >
                    <Download size={14} />
                    <span>Export Scored CSV</span>
                  </button>
                </div>

                {/* Scored Applicants Table */}
                <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-100 dark:bg-slate-900 font-bold text-slate-600 dark:text-slate-400">
                      <tr>
                        <th className="px-4 py-3">Applicant ID</th>
                        <th className="px-4 py-3">Name</th>
                        <th className="px-4 py-3">Loan Amount</th>
                        <th className="px-4 py-3">Predicted Tier</th>
                        <th className="px-4 py-3">Low Risk %</th>
                        <th className="px-4 py-3">Primary Driver</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200 dark:divide-slate-800 bg-white dark:bg-slate-950">
                      {batchResult.rows.map((r, i) => (
                        <tr key={i} className="hover:bg-slate-50 dark:hover:bg-slate-900/50">
                          <td className="px-4 py-3 font-mono font-semibold">{r.applicant_id}</td>
                          <td className="px-4 py-3 font-semibold text-slate-900 dark:text-white">{r.name}</td>
                          <td className="px-4 py-3">${r.loan_amount.toLocaleString()}</td>
                          <td className="px-4 py-3">
                            <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold ${
                              r.prediction === 'Low Risk'
                                ? 'bg-emerald-500/10 text-emerald-600'
                                : r.prediction === 'Medium Risk'
                                ? 'bg-amber-500/10 text-amber-600'
                                : 'bg-rose-500/10 text-rose-600'
                            }`}>
                              {r.prediction}
                            </span>
                          </td>
                          <td className="px-4 py-3 font-bold">{(r.probability_low * 100).toFixed(0)}%</td>
                          <td className="px-4 py-3 text-slate-500">{r.top_driver}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default LoanApplication;
