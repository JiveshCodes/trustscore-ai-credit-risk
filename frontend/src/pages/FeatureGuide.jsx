import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import {
  BookOpen, Brain, Activity, TrendingUp, ArrowRight, CheckCircle2, Sparkles, BarChart3, FileText, Cpu, Zap
} from 'lucide-react';


const featureModules = [
  {
    id: 'loan_brackets',
    title: 'Loan Facility Brackets & Capital Pooling',
    category: 'Risk Analytics',
    icon: <BarChart3 size={18} className="text-cyan-500" />,
    gradientClass: 'from-cyan-500 to-blue-600',
    shortDesc: 'Aggregates credit risk exposure across requested capital facility size tiers.',
    overview: `The Loan Bracket Distribution engine classifies incoming credit requests into discrete capital brackets (< ₹25k, ₹25k–₹50k, ₹50k–₹100k, and ₹100k+). This enables portfolio managers to monitor concentration risk and enforce liquidity buffers on high-exposure tiers.`,
    formula: `Exposure_tier(B) = ∑_{i ∈ B} LoanAmount_i   |   ConcentrationRatio(B) = Exposure_tier(B) / TotalPortfolioExposure`,
    diagramSteps: [
      { step: '01', title: 'Application Ingestion', desc: 'Borrower submits requested facility size (e.g. ₹45,000).' },
      { step: '02', title: 'Tier Segmentation', desc: 'Engine maps request to discrete bucket: [₹25k – ₹50k].' },
      { step: '03', title: 'Risk Weighting', desc: 'Applies capital reserve factor (Basel III Tier-1 rules based on bracket).' },
      { step: '04', title: 'Telemetry Update', desc: 'Aggregates live volume into active dashboard exposure histogram.' }
    ],
    example: {
      borrower: 'Aarav Sharma (ID: #CR-8821)',
      request: '₹45,000 Working Capital Facility',
      computation: 'Facility falls in [25k–50k] bracket. Bracket volume increases by ₹45,000. If total portfolio volume is ₹5,00,000, this bucket now represents exactly 9.0% concentration share.',
      verdict: 'Approved within normal Tier-2 liquidity limits.'
    }
  },
  {
    id: 'timeline',
    title: '6-Month Rolling Telemetry & Approval Velocity',
    category: 'Telemetry',
    icon: <TrendingUp size={18} className="text-brand-500" />,
    gradientClass: 'from-brand-500 to-purple-600',
    shortDesc: 'Tracks longitudinal underwriting trends and automated approval vs. rejection ratios.',
    overview: `The Rolling Telemetry engine continuously aggregates monthly evaluation logs to calculate systemic acceptance velocity. This highlights macro-economic shifts in applicant creditworthiness and detects potential model drift over time.`,
    formula: `ApprovalVelocity_m = (Count(Approved_m) / TotalEvaluations_m) × 100%`,
    diagramSteps: [
      { step: '01', title: 'Event Logging', desc: 'Every model prediction emits an immutable timestamped audit record.' },
      { step: '02', title: 'Window Aggregation', desc: 'Groups records by calendar month (t-5 to t_current).' },
      { step: '03', title: 'Ratio Smoothing', desc: 'Computes exponential moving average of approval vs rejection divergence.' },
      { step: '04', title: 'Visual Rendering', desc: 'Renders dual-color area curve with SHA-256 cryptographic proof.' }
    ],
    example: {
      borrower: 'Cohort Analysis (March 2026 vs June 2026)',
      request: 'Systemic Underwriting Audit',
      computation: 'In March, 120 applications processed with 96 approved (80.0% Approval Ratio). In June, 180 processed with 126 approved (70.0% Approval Ratio). The 10% tightening reflects updated inflation fallback rules.',
      verdict: 'System operating within acceptable risk tolerance thresholds.'
    }
  },
  {
    id: 'portfolio_exposure',
    title: 'Risk Classifications & Exposure Share',
    category: 'Risk Analytics',
    icon: <Activity size={18} className="text-purple-500" />,
    gradientClass: 'from-purple-500 to-pink-600',
    shortDesc: 'Segmenting total active capital into Low, Medium, and High default risk classifications.',
    overview: `Every application scored by the AI engine is assigned a continuous default probability p ∈ [0, 1]. The exposure engine maps this probability to discrete risk tiers using calibrated decision thresholds.`,
    formula: `RiskTier(p) = { Low if p ≤ 0.25; Medium if 0.25 < p ≤ 0.65; High if p > 0.65 }`,
    diagramSteps: [
      { step: '01', title: 'Probability Output', desc: 'XGBoost classifier outputs probability p = 0.72 of 90-day default.' },
      { step: '02', title: 'Threshold Mapping', desc: 'Since 0.72 > 0.65 threshold, application is tagged High Risk.' },
      { step: '03', title: 'Collateral Rule', desc: 'High Risk triggers requirement for 120% collateral coverage.' },
      { step: '04', title: 'Exposure Donut', desc: 'Aggregates balance into High Risk slice on executive dashboard.' }
    ],
    example: {
      borrower: 'Meera Patel (ID: #CR-3304)',
      request: '₹85,000 Personal Facility (Credit Score: 580)',
      computation: 'Model computes default probability p = 0.68. Classified as High Risk. Added to High Risk exposure tier, raising High Risk share to 33.3%.',
      verdict: 'Requires senior underwriter sign-off and enhanced interest surcharge.'
    }
  },
  {
    id: 'xai_engine',
    title: 'Explainable AI (XAI) & SHAP Attributions',
    category: 'Core AI Engine',
    icon: <Brain size={18} className="text-emerald-500" />,
    gradientClass: 'from-emerald-500 to-teal-600',
    shortDesc: 'Game-theoretic Shapley value attributions explaining individual underwriting decisions.',
    overview: `To comply with fair lending regulations (ECOA/FCRA), our platform rejects black-box AI. We integrate exact Shapley Additive exPlanations (SHAP) to decompose any prediction into individual feature contributions relative to the systemic baseline.`,
    formula: `f(x) = φ_0 + ∑_{i=1}^{M} φ_i(x)   where φ_i is the marginal Shapley contribution of feature i`,
    diagramSteps: [
      { step: '01', title: 'Baseline Expectation', desc: 'System starts at average cohort approval probability (Base φ_0 = 54%).' },
      { step: '02', title: 'Positive Drivers (+)', desc: 'High Credit Score (+22%) & High Annual Income (+14%) push score up.' },
      { step: '03', title: 'Negative Drivers (-)', desc: 'High Debt-to-Income ratio (-18%) pulls final probability down.' },
      { step: '04', title: 'Cryptographic Proof', desc: 'Final score (72% Approval) is signed and attached to audit report.' }
    ],
    example: {
      borrower: 'Rohan Gupta (ID: #CR-9912)',
      request: 'Explainable Rejection Notice Inquiry',
      computation: 'Base prediction φ_0 = 0.54. Feature attributions: Credit Score (540) contributes -0.28. Debt-to-Income (52%) contributes -0.16. Employment Length (6 yrs) contributes +0.08. Final probability = 0.54 - 0.28 - 0.16 + 0.08 = 0.18 (Rejected).',
      verdict: 'Primary adverse action reasons: 1. Low credit bureau score. 2. Elevated DTI ratio.'
    }
  },
  {
    id: 'underwriting',
    title: 'Automated Underwriting Waterfall Studio',
    category: 'Core AI Engine',
    icon: <Cpu size={18} className="text-amber-500" />,
    gradientClass: 'from-amber-500 to-orange-600',
    shortDesc: 'Multi-stage decision engine with automated fallback rules and policy checks.',
    overview: `Our automated underwriting studio evaluates applications through a strict 4-stage validation waterfall before invoking the neural classifier. If any mandatory regulatory check fails (e.g., underage or active bankruptcy), the application exits immediately to save inference compute.`,
    formula: `Decision = Waterfall_Check(ID) ∧ Bureau_Check(Credit) ∧ Policy_Check(DTI ≤ 60%) ∧ AI_Score(p < threshold)`,
    diagramSteps: [
      { step: '01', title: 'Stage 1: KYC / Identity', desc: 'Verifies PAN/Aadhaar cryptographic match and age requirement.' },
      { step: '02', title: 'Stage 2: Policy Rules', desc: 'Ensures Debt-to-Income (DTI) ≤ 60% and no active defaults.' },
      { step: '03', title: 'Stage 3: ML Evaluation', desc: 'Runs XGBoost ensemble model on 48 engineered credit features.' },
      { step: '04', title: 'Stage 4: LTI Fallback', desc: 'Optimizes Loan-to-Income terms if requested amount exceeds limits.' }
    ],
    example: {
      borrower: 'Simran Kaur (ID: #CR-1109)',
      request: '₹1,50,000 Business Expansion Loan',
      computation: 'Passed Stage 1 & 2. In Stage 3, AI model scored medium risk (p=0.42). Stage 4 fallback engine recommended optimizing loan amount from ₹1.5L down to ₹1.2L to achieve instant approval.',
      verdict: 'Approved with LTI fallback condition (₹1,20,000 at 11.5% APR).'
    }
  },
  {
    id: 'telemetry',
    title: 'XGBoost Pipeline Validation & Tuning Metadata',
    category: 'Model Quant',
    icon: <Activity size={18} className="text-rose-500" />,
    gradientClass: 'from-rose-500 to-red-600',
    shortDesc: 'Real-time telemetry tracking model F1 score, ROC-AUC, and hyperparameter stability.',
    overview: `The platform operates an auto-tuned XGBoost Classifier ensemble. To ensure high precision and recall on imbalanced credit data, our validation pipeline continuously monitors out-of-fold F1-score, Area Under the ROC Curve (AUC), and Gini coefficient.`,
    formula: `L(φ) = ∑_i l(y_i, ŷ_i) + ∑_k Ω(f_k)   where Ω(f) = γT + 0.5λ||w||^2 (Regularization)`,
    diagramSteps: [
      { step: '01', title: 'Tree Boosting Ensemble', desc: 'Combines 150 gradient-boosted decision trees trained on historical loans.' },
      { step: '02', title: 'Imbalance Weighting', desc: 'Applies scale_pos_weight = 3.2 to balance default vs paid instances.' },
      { step: '03', title: 'Cross-Validation', desc: 'Evaluates 5-fold stratified validation (Current Mean F1: 92.3%).' },
      { step: '04', title: 'Runtime Inference', desc: 'Executes sub-10ms evaluation per applicant with zero memory leaks.' }
    ],
    example: {
      borrower: 'Model Health Check #MH-2026-07',
      request: 'Production Pipeline Verification',
      computation: 'Validated on 10,000 holdout applications. Precision: 94.1%, Recall: 90.6%, F1 Score: 92.3%, ROC-AUC: 0.978. Zero degradation detected compared to training epoch.',
      verdict: 'Model certified for production deployment by Quantitative Risk Board.'
    }
  }
];

const FeatureGuideContent = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const activeFeatureId = searchParams.get('feature') || 'loan_brackets';
  const activeFeature = featureModules.find(f => f.id === activeFeatureId) || featureModules[0];

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [activeFeatureId]);

  const handleSelectFeature = (id) => {
    setSearchParams({ feature: id });
  };


  return (
    <div className="space-y-8 animate-fade-in pb-16">
      {/* Top Banner Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 p-7 rounded-3xl bg-gradient-to-r from-white/90 via-indigo-50/60 to-purple-50/60 dark:from-slate-900/90 dark:via-indigo-950/40 dark:to-purple-950/40 border border-white/80 dark:border-white/10 backdrop-blur-xl shadow-card">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-black uppercase tracking-widest bg-gradient-to-r from-brand-500/15 via-purple-500/15 to-pink-500/15 text-brand-600 dark:text-brand-400 border border-brand-500/30">
              <BookOpen size={14} className="text-brand-500 animate-pulse" />
              Platform Knowledge Base & Architecture
            </span>
          </div>
          <h1 className="text-3xl font-black tracking-tight bg-gradient-to-r from-slate-900 via-brand-600 to-purple-600 dark:from-white dark:via-brand-300 dark:to-purple-300 bg-clip-text text-transparent">
            System Feature Specification Guide
          </h1>
          <p className="text-slate-600 dark:text-slate-300 mt-1 text-sm font-medium">
            Explore detailed algorithmic diagrams, mathematical formulations, and concrete enterprise examples for every platform module.
          </p>
        </div>
        <button
          onClick={() => navigate('/')}
          className="flex items-center justify-center gap-2 rounded-2xl bg-slate-900 dark:bg-white hover:bg-slate-800 dark:hover:bg-slate-100 text-white dark:text-slate-900 font-black text-xs px-5 py-3 shadow-lg uppercase tracking-wider transition-all self-start md:self-auto"
        >
          <span>Back to Dashboard</span>
          <ArrowRight size={15} />
        </button>
      </div>

      {/* Main Layout Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Sidebar Selector (4 columns) */}
        <div className="lg:col-span-4 space-y-3">
          <div className="px-3 py-1 text-xs font-black uppercase tracking-widest text-slate-400 dark:text-slate-500">
            Select Platform Module ({featureModules.length})
          </div>
          <div className="space-y-2">
            {featureModules.map((mod) => {
              const isActive = mod.id === activeFeature?.id;
              return (
                <div
                  key={mod.id}
                  onClick={() => handleSelectFeature(mod.id)}
                  className={`glass-card rounded-2xl p-4 cursor-pointer transition-all duration-200 flex items-center justify-between border ${
                    isActive
                      ? 'border-brand-500 bg-gradient-to-r from-brand-500/15 via-purple-500/10 to-transparent shadow-lg shadow-brand-500/15 scale-[1.02]'
                      : 'border-white/60 dark:border-white/10 hover:border-brand-500/40 hover:bg-white/90 dark:hover:bg-slate-900/90'
                  }`}
                >
                  <div className="flex items-center gap-3.5 min-w-0">
                    <div className={`p-3 rounded-xl bg-gradient-to-tr ${mod.gradientClass} text-white shadow-md flex-shrink-0`}>
                      {mod.icon}
                    </div>
                    <div className="min-w-0">
                      <span className="text-[10px] font-black uppercase tracking-wider text-brand-600 dark:text-brand-400 block truncate">
                        {mod.category}
                      </span>
                      <h4 className={`text-sm font-black truncate ${isActive ? 'text-slate-900 dark:text-white' : 'text-slate-700 dark:text-slate-300'}`}>
                        {mod.title}
                      </h4>
                    </div>
                  </div>
                  <ArrowRight size={18} className={`flex-shrink-0 transition-transform ${isActive ? 'text-brand-500 translate-x-1' : 'text-slate-400'}`} />
                </div>
              );
            })}
          </div>
        </div>

        {/* Active Feature Deep-Dive Content (8 columns) */}
        <div className="lg:col-span-8 space-y-6">
          {/* Module Header Card */}
          <div className="glass-card rounded-3xl p-7 border-t-4 border-t-brand-500 shadow-card space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <span className="px-3 py-1 rounded-full text-[11px] font-black uppercase tracking-widest bg-brand-500/15 text-brand-600 dark:text-brand-400 border border-brand-500/30">
                  {activeFeature?.category}
                </span>
                <span className="px-3 py-1 rounded-full text-[11px] font-black uppercase tracking-widest bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 flex items-center gap-1">
                  <CheckCircle2 size={12} /> Live in v2.4 Engine
                </span>
              </div>
              <span className="text-xs font-mono font-bold text-slate-400">Module ID: #{activeFeature?.id?.toUpperCase()}</span>
            </div>
            <h2 className="text-2xl sm:text-3xl font-black text-slate-900 dark:text-white tracking-tight">
              {activeFeature?.title}
            </h2>
            <p className="text-sm font-medium text-slate-600 dark:text-slate-300 leading-relaxed">
              {activeFeature?.overview}
            </p>
          </div>

          {/* Architecture Diagram Steps Box */}
          <div className="glass-card rounded-3xl p-7 border-t-4 border-t-purple-500 shadow-card space-y-5">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-black text-slate-900 dark:text-white flex items-center gap-2.5">
                  <span className="p-2 rounded-xl bg-purple-500/15 text-purple-600 dark:text-purple-400">
                    <Activity size={18} />
                  </span>
                  Architectural Execution Waterfall & Diagram
                </h3>
                <p className="text-xs font-bold text-slate-500 dark:text-slate-400 mt-0.5">Step-by-step data processing flow from ingestion to prediction output</p>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 pt-2">
              {(activeFeature?.diagramSteps || []).map((s, idx) => (
                <div key={idx} className="rounded-2xl p-4 bg-white/70 dark:bg-slate-900/70 border border-slate-200/80 dark:border-slate-800 space-y-2 relative group hover:border-brand-500/50 transition-all">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-black text-brand-500 px-2 py-0.5 rounded-lg bg-brand-500/10 border border-brand-500/20">
                      STEP {s.step}
                    </span>
                    {idx < (activeFeature?.diagramSteps?.length || 0) - 1 && (
                      <ArrowRight size={14} className="text-slate-300 dark:text-slate-600 hidden xl:block" />
                    )}
                  </div>
                  <h4 className="text-xs font-black text-slate-900 dark:text-white pt-1">{s.title}</h4>
                  <p className="text-[11px] font-medium text-slate-600 dark:text-slate-300 leading-relaxed">{s.desc}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Mathematical Formulation Box */}
          <div className="glass-card rounded-3xl p-7 border-t-4 border-t-cyan-500 shadow-card space-y-4">
            <div className="flex items-center gap-2.5">
              <span className="p-2 rounded-xl bg-cyan-500/15 text-cyan-600 dark:text-cyan-400">
                <FileText size={18} />
              </span>
              <div>
                <h3 className="text-lg font-black text-slate-900 dark:text-white">Mathematical & Algorithmic Formulation</h3>
                <p className="text-xs font-bold text-slate-500 dark:text-slate-400">Core equation evaluated at runtime during credit assessment</p>
              </div>
            </div>
            <div className="p-4 rounded-2xl bg-slate-900 text-slate-100 font-mono text-xs overflow-x-auto border border-cyan-500/30 shadow-inner">
              <div className="flex items-center gap-2 text-cyan-400 text-[10px] uppercase font-bold mb-1.5 border-b border-slate-800 pb-1">
                <Zap size={12} /> Exact Core Engine Equation
              </div>
              <p className="py-2 text-brand-300 font-bold tracking-wide">{activeFeature?.formula}</p>
            </div>
          </div>

          {/* Concrete Enterprise Example Box */}
          <div className="glass-card rounded-3xl p-7 border-t-4 border-t-amber-500 shadow-card space-y-5">
            <div className="flex items-center gap-2.5">
              <span className="p-2 rounded-xl bg-amber-500/15 text-amber-600 dark:text-amber-400">
                <Sparkles size={18} />
              </span>
              <div>
                <h3 className="text-lg font-black text-slate-900 dark:text-white">Concrete Enterprise Scenario & Numerical Example</h3>
                <p className="text-xs font-bold text-slate-500 dark:text-slate-400">Real-world walk-through demonstrating system inputs and outputs</p>
              </div>
            </div>

            <div className="rounded-2xl bg-white/80 dark:bg-slate-900/80 border border-slate-200/80 dark:border-slate-800 p-5 space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 border-b border-slate-200/60 dark:border-slate-800 pb-4">
                <div>
                  <span className="text-[10px] font-black uppercase tracking-wider text-slate-400 block">Applicant Profile</span>
                  <span className="text-xs font-black text-slate-900 dark:text-white mt-0.5 block">{activeFeature?.example?.borrower}</span>
                </div>
                <div>
                  <span className="text-[10px] font-black uppercase tracking-wider text-slate-400 block">Requested Action / Parameter</span>
                  <span className="text-xs font-black text-brand-600 dark:text-brand-400 mt-0.5 block">{activeFeature?.example?.request}</span>
                </div>
              </div>

              <div>
                <span className="text-[10px] font-black uppercase tracking-wider text-slate-400 block mb-1">Algorithmic Computation & State Transition</span>
                <p className="text-xs font-medium text-slate-700 dark:text-slate-300 leading-relaxed bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200/60 dark:border-slate-800">
                  {activeFeature?.example?.computation}
                </p>
              </div>

              <div className="flex items-center justify-between pt-2">
                <span className="text-xs font-black uppercase tracking-wider text-slate-400">Final System Verdict</span>
                <span className="px-3.5 py-1.5 rounded-xl text-xs font-black bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5 shadow-sm">
                  <CheckCircle2 size={14} /> {activeFeature?.example?.verdict}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

class FeatureGuide extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error("FeatureGuide rendering error:", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="p-8 rounded-3xl bg-rose-50 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-800 text-center space-y-4 my-8">
          <h2 className="text-xl font-bold text-rose-600 dark:text-rose-400">Unable to load Feature Guide</h2>
          <p className="text-sm font-mono text-slate-700 dark:text-slate-300 bg-white/50 dark:bg-slate-900/50 p-4 rounded-xl inline-block max-w-xl overflow-auto">
            {this.state.error?.message || "Unknown rendering exception occurred."}
          </p>
          <div>
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="px-4 py-2 rounded-xl bg-rose-600 text-white font-bold text-xs shadow-md hover:bg-rose-700 transition-all"
            >
              Reload Page
            </button>
          </div>
        </div>
      );
    }
    return <FeatureGuideContent />;
  }
}

export default FeatureGuide;
