import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Mail, Lock, User as UserIcon, Shield, AlertCircle, ArrowRight, Layers, FileText } from 'lucide-react';

const Register = () => {
  const { register } = useAuth();
  const navigate = useNavigate();
  
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('Loan Officer');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name || !email || !password || !role) {
      setError('Please fill in all fields');
      return;
    }
    
    setError('');
    setSuccess('');
    setLoading(true);
    
    try {
      await register(name, email, password, role);
      setSuccess('Account created successfully! Redirecting to login...');
      setTimeout(() => {
        navigate('/login');
      }, 2000);
    } catch (err) {
      setError(err.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  const [activeSlide, setActiveSlide] = useState(0);
  const slides = [
    {
      title: "Role-Based Access (RBAC)",
      tagline: "Secure Credit Portals",
      description: "Manage system permissions for Admins and Loan Officers to review profiles, evaluate loans, and restrict sensitive actions.",
      icon: <UserIcon className="text-brand-500" size={18} />,
      visual: (
        <div className="w-full max-w-sm rounded-lg bg-slate-900 border border-slate-800 p-4 space-y-3 shadow-xl">
          <div className="flex justify-between items-center text-[9px] font-bold text-slate-500 uppercase tracking-wider">
            <span>Access Control Roles</span>
            <span className="text-brand-400 font-bold">Active Roles</span>
          </div>
          <div className="space-y-2 text-[10px]">
            <div className="flex items-center justify-between p-2 rounded bg-slate-950/40 border border-slate-800/60">
              <span className="font-bold text-white">System Administrator</span>
              <span className="text-[8px] bg-indigo-500/10 text-indigo-400 rounded px-1.5 py-0.5 uppercase font-black">All Privileges</span>
            </div>
            <div className="flex items-center justify-between p-2 rounded bg-slate-950/40 border border-slate-800/60">
              <span className="font-bold text-white">Loan Officer</span>
              <span className="text-[8px] bg-brand-500/10 text-brand-400 rounded px-1.5 py-0.5 uppercase font-black">Create & Evaluate</span>
            </div>
          </div>
        </div>
      )
    },
    {
      title: "Explainable Risk Pipeline",
      tagline: "Transparent Evaluation Results",
      description: "Exposes raw local model weights for every evaluation, giving credit compliance teams instant access to audit prediction parameters.",
      icon: <Shield className="text-indigo-400" size={18} />,
      visual: (
        <div className="w-full max-w-sm rounded-lg bg-slate-900 border border-slate-800 p-4 space-y-3.5 shadow-xl">
          <div className="flex justify-between items-center text-[9px] font-bold text-slate-500 uppercase tracking-wider">
            <span>Explainable AI Core</span>
            <span className="rounded bg-brand-500/10 px-2 py-0.5 text-[9px] text-brand-400 font-bold uppercase">Dynamic SHAP</span>
          </div>
          <div className="space-y-2 text-[10px] text-slate-400">
            <div className="flex justify-between">
              <span>Low Risk Confidence</span>
              <span className="text-emerald-400 font-bold">85%</span>
            </div>
            <div className="flex justify-between">
              <span>Medium Risk Confidence</span>
              <span className="text-amber-400 font-bold">10%</span>
            </div>
            <div className="flex justify-between">
              <span>High Risk Confidence</span>
              <span className="text-rose-450 font-bold">5%</span>
            </div>
          </div>
        </div>
      )
    },
    {
      title: "Historical Decision Logs",
      tagline: "Regulatory Audit Logs",
      description: "Keeps an immutable registry of all credit evaluations. Download reports, run audits, and analyze model drift seamlessly.",
      icon: <FileText className="text-emerald-400" size={18} />,
      visual: (
        <div className="w-full max-w-sm rounded-lg bg-slate-900 border border-slate-800 p-4 shadow-xl text-center space-y-2.5">
          <div className="inline-flex h-9 w-9 items-center justify-center rounded bg-indigo-500/10 text-indigo-400 mb-1">
            <FileText size={18} />
          </div>
          <h4 className="text-xs font-bold text-slate-200">System Activity Registry</h4>
          <p className="text-[9px] text-slate-500 leading-relaxed max-w-[200px] mx-auto">
            Tracks user audits, customer updates, and PDF logs dynamically.
          </p>
        </div>
      )
    }
  ];

  useEffect(() => {
    const timer = setInterval(() => {
      setActiveSlide((prev) => (prev + 1) % slides.length);
    }, 4500);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="relative flex min-h-screen overflow-hidden bg-slate-950 w-full font-sans">
      {/* Subtle Background spot glows */}
      <div className="absolute top-0 right-1/4 h-[500px] w-[500px] rounded-full glow-spot-1 opacity-20 blur-3xl pointer-events-none" />
      <div className="absolute bottom-0 left-1/4 h-[400px] w-[400px] rounded-full glow-spot-2 opacity-25 blur-3xl pointer-events-none" style={{ animationDelay: '2s' }} />

      {/* Left Column: Slideshow */}
      <div className="hidden lg:flex lg:w-1/2 flex-col justify-between p-16 border-r border-slate-900 bg-slate-950/20 backdrop-blur-sm z-10 select-none">
        {/* Logo */}
        <div className="flex items-center gap-2">
          <div className="flex h-7 w-7 items-center justify-center rounded bg-brand-600">
            <Shield className="text-white" size={14} />
          </div>
          <span className="text-[14px] font-black tracking-tight text-white uppercase">
            TrustScore <span className="text-brand-500">AI</span>
          </span>
        </div>

        {/* Carousel Visuals */}
        <div className="space-y-8 max-w-sm my-auto">
          <div className="min-h-[120px] flex items-center justify-center">
            {slides[activeSlide].visual}
          </div>

          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className="rounded bg-slate-900 border border-slate-800 p-1.5">
                {slides[activeSlide].icon}
              </div>
              <div className="flex flex-col">
                <span className="text-[9px] font-bold uppercase tracking-wider text-brand-500">
                  {slides[activeSlide].tagline}
                </span>
                <h2 className="text-lg font-bold text-white">
                  {slides[activeSlide].title}
                </h2>
              </div>
            </div>
            <p className="text-slate-400 text-xs leading-relaxed min-h-[50px]">
              {slides[activeSlide].description}
            </p>
          </div>

          {/* Dots */}
          <div className="flex gap-1.5">
            {slides.map((_, idx) => (
              <button
                key={idx}
                onClick={() => setActiveSlide(idx)}
                className={`h-1 rounded-full transition-all duration-200 ${
                  activeSlide === idx ? 'w-6 bg-brand-500' : 'w-1.5 bg-slate-800'
                }`}
              />
            ))}
          </div>
        </div>

        <p className="text-[10px] text-slate-500">
          TrustScore AI Credit Engine v2.4.1 © All rights reserved.
        </p>
      </div>

      {/* Right Column: Form */}
      <div className="w-full lg:w-1/2 flex items-center justify-center p-8 z-10 relative">
        <div className="w-full max-w-sm space-y-6">
          {/* Logo on Mobile */}
          <div className="flex lg:hidden flex-col items-center text-center mb-4">
            <div className="flex h-10 w-10 items-center justify-center rounded bg-brand-600 mb-2">
              <Shield className="text-white" size={20} />
            </div>
            <h1 className="text-2xl font-black text-white uppercase tracking-tight">
              TrustScore <span className="text-brand-500">AI</span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">Enterprise Risk Management Dashboard</p>
          </div>

          {/* Form Card */}
          <div className="glass-card rounded-lg bg-slate-900 p-8 shadow-xl border border-slate-800/80 space-y-5">
            <div>
              <h2 className="text-lg font-bold text-white">Get Started</h2>
              <p className="text-[11px] text-slate-500 mt-0.5">Please sign up for an evaluator credential account</p>
            </div>

            {error && (
              <div className="flex items-center gap-2 rounded bg-rose-500/10 border border-rose-500/20 p-2.5 text-[11px] text-rose-400">
                <AlertCircle size={14} />
                <span>{error}</span>
              </div>
            )}

            {success && (
              <div className="flex items-center gap-2 rounded bg-emerald-500/10 border border-emerald-500/20 p-2.5 text-[11px] text-emerald-400">
                <Shield size={14} />
                <span>{success}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-[9px] font-bold text-slate-400 uppercase tracking-wider mb-1.5">
                  Full Name
                </label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-500">
                    <UserIcon size={14} />
                  </span>
                  <input
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 text-white pl-9 pr-3 py-2 rounded text-xs outline-none focus:border-brand-500 transition-all"
                    placeholder="John Doe"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block text-[9px] font-bold text-slate-400 uppercase tracking-wider mb-1.5">
                  Business Email
                </label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-500">
                    <Mail size={14} />
                  </span>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 text-white pl-9 pr-3 py-2 rounded text-xs outline-none focus:border-brand-500 transition-all"
                    placeholder="name@bank.com"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block text-[9px] font-bold text-slate-400 uppercase tracking-wider mb-1.5">
                  Password
                </label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-500">
                    <Lock size={14} />
                  </span>
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 text-white pl-9 pr-3 py-2 rounded text-xs outline-none focus:border-brand-500 transition-all"
                    placeholder="••••••••"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block text-[9px] font-bold text-slate-400 uppercase tracking-wider mb-1.5">
                  System Role
                </label>
                <select
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 text-white px-3 py-2 rounded text-xs outline-none focus:border-brand-500 cursor-pointer"
                >
                  <option value="Loan Officer">Loan Officer (Standard)</option>
                  <option value="Admin">System Administrator</option>
                </select>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="flex w-full items-center justify-center gap-1.5 rounded bg-brand-500 hover:bg-brand-600 py-2.5 text-xs font-bold text-white shadow-action transition-all disabled:opacity-50"
              >
                {loading ? (
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
                ) : (
                  <>
                    <span>Create Evaluator Account</span>
                    <ArrowRight size={13} />
                  </>
                )}
              </button>
            </form>
          </div>

          <p className="text-center text-[10px] text-slate-650">
            Already have an account?{' '}
            <Link to="/login" className="text-brand-500 font-semibold hover:underline">
              Authenticate here
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Register;
