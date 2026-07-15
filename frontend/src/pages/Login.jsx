import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { 
  Mail, Lock, AlertCircle, ArrowRight, ShieldCheck, 
  Brain, Sparkles, Cpu, Activity, Fingerprint, 
  CheckCircle2, Zap, ArrowDown
} from 'lucide-react';

const Login = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  // Active step for the storytelling hero pipeline (0 to 5)
  const [activeStep, setActiveStep] = useState(0);

  const storySteps = [
    { label: "Borrower Profile", sub: "FCRA Data Ingestion", icon: Fingerprint, color: "text-[#F8FAFC]" },
    { label: "AI Analysis", sub: "48 Quantile Variables", icon: Cpu, color: "text-[#FBBF24]" },
    { label: "Neural Network Processing", sub: "Deep Ensemble Evaluation", icon: Brain, color: "text-[#F97316]" },
    { label: "Risk Prediction", sub: "Default Probability: 3.2%", icon: Activity, color: "text-[#F97316]" },
    { label: "SHAP Explanation", sub: "+14% Income Attribution", icon: Sparkles, color: "text-[#10B981]" },
    { label: "Approved Decision", sub: "Autonomous Low-Risk Tier", icon: CheckCircle2, color: "text-[#10B981]" }
  ];

  useEffect(() => {
    const timer = setInterval(() => {
      setActiveStep((prev) => (prev + 1) % storySteps.length);
    }, 2800);
    return () => clearInterval(timer);
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email || !password) {
      setError('Please provide corporate evaluator credentials');
      return;
    }
    setError('');
    setLoading(true);
    
    try {
      await login(email, password);
      navigate('/');
    } catch (err) {
      setError(err.message || 'Authentication failed. Verify credentials.');
    } finally {
      setLoading(false);
    }
  };

  const handleFillDemo = (demoEmail, demoPassword) => {
    setEmail(demoEmail);
    setPassword(demoPassword);
    setError('');
  };

  return (
    <div className="relative min-h-screen w-full overflow-hidden bg-[#0B0F19] text-[#F8FAFC] font-sans selection:bg-[#F97316] selection:text-white flex items-center justify-center">
      
      {/* Soft Cinematic Glow Layers (Ultra-Subtle & Elegant) */}
      <div className="absolute top-1/4 left-1/4 h-[420px] w-[420px] rounded-full bg-[#F97316]/10 blur-[150px] pointer-events-none" />
      <div className="absolute bottom-1/4 right-1/4 h-[400px] w-[400px] rounded-full bg-[#10B981]/10 blur-[160px] pointer-events-none" />

      {/* Extremely Faint Grid */}
      <div 
        className="absolute inset-0 opacity-[0.025] pointer-events-none" 
        style={{ 
          backgroundImage: 'radial-gradient(circle at 1px 1px, #94A3B8 1px, transparent 0)', 
          backgroundSize: '48px 48px' 
        }} 
      />

      {/* Main Container: Generous Whitespace & Clear Hierarchy */}
      <div className="relative z-10 w-full max-w-6xl mx-auto px-6 sm:px-12 py-12 flex flex-col lg:flex-row items-center justify-between gap-16 lg:gap-24">
        
        {/* =======================================================
            LEFT HERO SECTION: THE VISUAL STORYTELLING CENTERPIECE
            ======================================================= */}
        <div className="w-full lg:w-7/12 space-y-12">
          
          {/* Brand Identity & Tagline */}
          <div className="space-y-4">
            <div className="inline-flex items-center gap-2.5 px-3.5 py-1.5 rounded-full bg-[#131A24] border border-[#94A3B8]/15 text-xs font-semibold text-[#94A3B8]">
              <Sparkles size={14} className="text-[#FBBF24]" />
              <span>Autonomous Quantitative Lending Suite</span>
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white leading-[1.08]">
              Credit intelligence, <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#F97316] via-[#FBBF24] to-[#10B981]">
                transparently explained.
              </span>
            </h1>

            <p className="text-[#94A3B8] text-base sm:text-lg max-w-md leading-relaxed font-normal">
              An institutional AI engine that evaluates risk and generates verifiable SHAP attributions in real time.
            </p>
          </div>

          {/* ONE CLEAN HERO VISUAL: 6-STEP ANIMATED AI STORY FLOW */}
          <div className="rounded-3xl bg-[#131A24]/70 border border-[#94A3B8]/15 p-6 sm:p-8 backdrop-blur-xl shadow-2xl relative overflow-hidden group">
            {/* Soft Ambient Inner Glow */}
            <div className="absolute -top-16 -right-16 h-36 w-36 rounded-full bg-[#F97316]/15 blur-2xl pointer-events-none" />

            <div className="flex items-center justify-between mb-8 pb-4 border-b border-[#94A3B8]/10">
              <div className="flex items-center gap-2.5">
                <Brain size={18} className="text-[#F97316]" />
                <span className="text-xs font-bold uppercase tracking-widest text-[#94A3B8]">
                  Autonomous Underwriting Pipeline
                </span>
              </div>
              <span className="inline-flex items-center gap-1.5 text-[11px] font-mono text-[#10B981]">
                <span className="h-1.5 w-1.5 rounded-full bg-[#10B981] animate-ping" />
                LIVE ENGINE DEMO
              </span>
            </div>

            {/* Visual Storytelling Pipeline Layout */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {storySteps.map((step, index) => {
                const IconComponent = step.icon;
                const isCurrent = activeStep === index;
                const isPassed = activeStep > index;

                return (
                  <div
                    key={step.label}
                    onClick={() => setActiveStep(index)}
                    className={`cursor-pointer rounded-2xl p-4 transition-all duration-300 border flex items-center gap-4 ${
                      isCurrent
                        ? 'bg-[#0B0F19] border-[#F97316]/60 shadow-lg scale-[1.02]'
                        : isPassed
                        ? 'bg-[#0B0F19]/40 border-[#94A3B8]/15 opacity-75'
                        : 'bg-transparent border-[#94A3B8]/10 opacity-50 hover:opacity-80'
                    }`}
                  >
                    <div className={`h-10 w-10 rounded-xl flex items-center justify-center shrink-0 transition-colors ${
                      isCurrent ? 'bg-[#F97316]/15 text-[#F97316]' : 'bg-[#131A24] text-[#94A3B8]'
                    }`}>
                      <IconComponent size={20} />
                    </div>

                    <div className="min-w-0 flex-1">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-white truncate block">
                          {step.label}
                        </span>
                        {isCurrent && (
                          <span className="text-[10px] font-mono font-extrabold text-[#F97316] uppercase">Active</span>
                        )}
                      </div>
                      <span className="text-[11px] text-[#94A3B8] truncate block mt-0.5 font-mono">
                        {step.sub}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Minimalist Key Metrics Summary Bar */}
            <div className="mt-8 pt-6 border-t border-[#94A3B8]/10 grid grid-cols-3 gap-4 text-center">
              <div>
                <div className="text-[10px] font-bold uppercase tracking-wider text-[#94A3B8]">AI Confidence</div>
                <div className="text-lg sm:text-xl font-black text-white font-mono mt-0.5">99.4%</div>
              </div>
              <div>
                <div className="text-[10px] font-bold uppercase tracking-wider text-[#94A3B8]">Loan Decision</div>
                <div className="text-lg sm:text-xl font-black text-[#10B981] mt-0.5">APPROVED</div>
              </div>
              <div>
                <div className="text-[10px] font-bold uppercase tracking-wider text-[#94A3B8]">SHAP Transparency</div>
                <div className="text-lg sm:text-xl font-black text-[#FBBF24] font-mono mt-0.5">VERIFIED</div>
              </div>
            </div>
          </div>
        </div>

        {/* =======================================================
            RIGHT COLUMN: FLOATING GLASS LOGIN CARD
            ======================================================= */}
        <div className="w-full max-w-md lg:w-5/12">
          <div className="rounded-3xl bg-[#131A24]/85 border border-[#94A3B8]/20 p-8 sm:p-10 backdrop-blur-2xl shadow-2xl relative transition-all duration-300 hover:border-[#F97316]/40">
            
            {/* Subtle Orange Glass Edge Glow */}
            <div className="absolute -inset-px rounded-3xl bg-gradient-to-b from-[#F97316]/20 to-transparent pointer-events-none opacity-60" />

            {/* Header */}
            <div className="relative z-10 mb-8 space-y-2">
              <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-lg bg-[#0B0F19] border border-[#94A3B8]/20 text-[11px] font-semibold text-[#F8FAFC]">
                <ShieldCheck size={14} className="text-[#10B981]" />
                <span>Enterprise Authentication</span>
              </div>
              <h2 className="text-2xl font-black tracking-tight text-white">
                Institutional Sign In
              </h2>
              <p className="text-xs text-[#94A3B8] leading-relaxed">
                Access your organization's quantitative credit models.
              </p>
            </div>

            {error && (
              <div className="relative z-10 mb-6 flex items-center gap-3 rounded-2xl bg-rose-500/10 border border-rose-500/25 p-3.5 text-xs text-rose-400 font-medium">
                <AlertCircle size={16} className="shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {/* Login Form */}
            <form onSubmit={handleSubmit} className="relative z-10 space-y-5">
              <div>
                <label className="block text-[11px] font-bold text-[#94A3B8] uppercase tracking-wider mb-2">
                  Work Email
                </label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-[#94A3B8]">
                    <Mail size={16} />
                  </span>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full bg-[#0B0F19] border border-[#94A3B8]/20 text-white pl-11 pr-4 py-3.5 rounded-2xl text-xs outline-none focus:border-[#F97316] transition-all placeholder:text-[#94A3B8]/40 font-medium"
                    placeholder="evaluator@bank.com"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block text-[11px] font-bold text-[#94A3B8] uppercase tracking-wider mb-2">
                  Password
                </label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-[#94A3B8]">
                    <Lock size={16} />
                  </span>
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full bg-[#0B0F19] border border-[#94A3B8]/20 text-white pl-11 pr-4 py-3.5 rounded-2xl text-xs outline-none focus:border-[#F97316] transition-all placeholder:text-[#94A3B8]/40 font-medium"
                    placeholder="••••••••••••"
                    required
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="flex w-full items-center justify-center gap-2 rounded-2xl bg-[#F97316] hover:bg-[#EA580C] py-4 text-xs font-bold text-white shadow-lg shadow-[#F97316]/20 transition-all duration-200 disabled:opacity-50 active:scale-[0.99] pt-4"
              >
                {loading ? (
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                ) : (
                  <>
                    <span>Sign In to Underwriting Suite</span>
                    <ArrowRight size={15} />
                  </>
                )}
              </button>
            </form>

            {/* 1-Click Minimalist Demo Shortcuts */}
            <div className="relative z-10 mt-8 pt-6 border-t border-[#94A3B8]/15 space-y-3">
              <div className="flex items-center justify-between text-[11px]">
                <span className="font-semibold text-[#94A3B8]">Demo Credentials</span>
                <span className="text-[10px] text-[#10B981] font-mono">1-Click Auto Fill</span>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <button
                  type="button"
                  onClick={() => handleFillDemo('admin@bank.com', 'admin123')}
                  className="flex items-center justify-between p-3 rounded-2xl bg-[#0B0F19]/80 hover:bg-[#0B0F19] border border-[#94A3B8]/15 hover:border-[#F97316]/40 text-left transition-all group"
                >
                  <div>
                    <div className="text-xs font-bold text-white group-hover:text-[#F97316] transition-colors">
                      Admin
                    </div>
                    <div className="text-[10px] font-mono text-[#94A3B8]">admin@bank.com</div>
                  </div>
                  <Zap size={14} className="text-[#94A3B8] group-hover:text-[#F97316] transition-colors" />
                </button>

                <button
                  type="button"
                  onClick={() => handleFillDemo('officer@bank.com', 'officer123')}
                  className="flex items-center justify-between p-3 rounded-2xl bg-[#0B0F19]/80 hover:bg-[#0B0F19] border border-[#94A3B8]/15 hover:border-[#10B981]/40 text-left transition-all group"
                >
                  <div>
                    <div className="text-xs font-bold text-white group-hover:text-[#10B981] transition-colors">
                      Quant Officer
                    </div>
                    <div className="text-[10px] font-mono text-[#94A3B8]">officer@bank.com</div>
                  </div>
                  <Zap size={14} className="text-[#94A3B8] group-hover:text-[#10B981] transition-colors" />
                </button>
              </div>
            </div>

          </div>
        </div>

      </div>
    </div>
  );
};

export default Login;
