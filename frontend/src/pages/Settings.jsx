import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';
import { Settings, Server, Key, Terminal, RefreshCw, Cpu, Database, AlertCircle } from 'lucide-react';

const SettingsPage = () => {
  const { user, lenderProfile, updateLenderProfile } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Form states for lender profile
  const [lenderName, setLenderName] = useState(lenderProfile.name);
  const [lenderType, setLenderType] = useState(lenderProfile.type);
  const [branchCode, setBranchCode] = useState(lenderProfile.branchCode);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    const fetchSettings = async () => {
      try {
        const res = await axios.get('/api/v1/analytics/dashboard');
        setData(res.data);
      } catch (err) {
        console.error(err);
        setError('Error retrieving active system settings.');
      } finally {
        setLoading(false);
      }
    };
    fetchSettings();
  }, []);

  const handleSaveProfile = (e) => {
    e.preventDefault();
    updateLenderProfile({
      name: lenderName,
      type: lenderType,
      branchCode: branchCode
    });
    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  if (loading) {
    return (
      <div className="flex h-[40vh] items-center justify-center">
        <div className="h-6 w-6 animate-spin rounded-full border-2 border-brand-500 border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-4xl pb-12">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
          System Settings
        </h1>
        <p className="text-slate-500 dark:text-slate-400 mt-1">
          Monitor system credentials, model variables, and deployment instructions.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Left: General configuration info */}
        <div className="md:col-span-2 space-y-6">

          {/* Lender Profile Settings */}
          <div className="glass-card rounded-2xl p-6 space-y-4">
            <h3 className="text-lg font-bold text-slate-800 dark:text-white flex items-center gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
              <Cpu size={18} className="text-brand-500" />
              <span>Lending Institution Profile</span>
            </h3>

            <form onSubmit={handleSaveProfile} className="space-y-4 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-slate-400 font-semibold mb-1">Institution / Lender Name</label>
                  <input
                    type="text"
                    value={lenderName}
                    onChange={(e) => setLenderName(e.target.value)}
                    className="w-full bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg px-3 py-2 text-slate-800 dark:text-white outline-none focus:border-brand-500 font-medium"
                    placeholder="e.g. Apex Capital"
                    required
                  />
                </div>
                <div>
                  <label className="block text-slate-400 font-semibold mb-1">Institution Type</label>
                  <select
                    value={lenderType}
                    onChange={(e) => setLenderType(e.target.value)}
                    className="w-full bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg px-3 py-2 text-slate-800 dark:text-white outline-none focus:border-brand-500 font-medium"
                  >
                    <option value="Retail Bank">Retail Bank</option>
                    <option value="Private Money Lender">Private Money Lender</option>
                    <option value="Fintech Lender">Fintech Lender</option>
                    <option value="Credit Union">Credit Union</option>
                    <option value="Microfinance Institution">Microfinance Institution</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Branch / Terminal ID</label>
                <input
                  type="text"
                  value={branchCode}
                  onChange={(e) => setBranchCode(e.target.value)}
                  className="w-full bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg px-3 py-2 text-slate-800 dark:text-white outline-none focus:border-brand-500 font-mono"
                  placeholder="e.g. HQ-NYC-01"
                  required
                />
              </div>

              <div className="flex items-center gap-3 pt-2">
                <button
                  type="submit"
                  className="rounded-xl bg-brand-500 hover:bg-brand-600 text-white font-bold px-4 py-2 shadow-action transition-all"
                >
                  Save Profile Configuration
                </button>
                {saveSuccess && (
                  <span className="text-emerald-500 font-semibold animate-pulse-slow">✓ Profile updated successfully!</span>
                )}
              </div>
            </form>
          </div>

          {/* System status details */}
          <div className="glass-card rounded-2xl p-6 space-y-4">
            <h3 className="text-lg font-bold text-slate-800 dark:text-white flex items-center gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
              <Server size={18} className="text-brand-500" />
              <span>Platform Connection Parameters</span>
            </h3>
            
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div>
                <span className="text-slate-400 block">Gateway Endpoint</span>
                <span className="font-semibold text-slate-800 dark:text-slate-200 mt-0.5 block break-all font-mono">http://localhost:8000</span>
              </div>
              <div>
                <span className="text-slate-400 block">Database Status</span>
                <span className="inline-flex items-center gap-1 font-semibold text-emerald-500 mt-0.5">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-ping"></span>
                  Active (SQLite engine)
                </span>
              </div>
              <div>
                <span className="text-slate-400 block">Encryption Algorithm</span>
                <span className="font-semibold text-slate-800 dark:text-slate-200 mt-0.5 block font-mono">HS256 (JWT Token Bearer)</span>
              </div>
              <div>
                <span className="text-slate-400 block">Active ML Model</span>
                <span className="font-semibold text-brand-500 mt-0.5 block font-mono">
                  {data?.model_comparison?.best_model || 'XGBoost'} (Best selected)
                </span>
              </div>
            </div>
          </div>

          {/* Retraining CLI instructions */}
          <div className="glass-card rounded-2xl p-6 space-y-4">
            <h3 className="text-lg font-bold text-slate-800 dark:text-white flex items-center gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
              <Terminal size={18} className="text-indigo-500" />
              <span>Retraining & Pipelines CLI Commands</span>
            </h3>

            <p className="text-xs text-slate-500 leading-relaxed">
              If you wish to refresh the synthetic data generator or retrain models using Logistic Regression, Random Forest, and XGBoost:
            </p>

            <div className="space-y-3.5">
              <div>
                <span className="text-[10px] font-bold text-slate-400 uppercase block mb-1">1. Generate Synthetic Datasets</span>
                <pre className="bg-slate-900 text-slate-200 p-3 rounded-xl text-xs font-mono select-all overflow-x-auto border border-slate-800">
                  python ml/generate_data.py
                </pre>
              </div>

              <div>
                <span className="text-[10px] font-bold text-slate-400 uppercase block mb-1">2. Run Training Pipeline & Auto-Select Best Model</span>
                <pre className="bg-slate-900 text-slate-200 p-3 rounded-xl text-xs font-mono select-all overflow-x-auto border border-slate-800">
                  python ml/pipeline.py
                </pre>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Security info */}
        <div className="md:col-span-1 space-y-6">
          {/* User profile details */}
          <div className="glass-card rounded-2xl p-6 space-y-4">
            <h3 className="text-lg font-bold text-slate-800 dark:text-white flex items-center gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
              <Key size={18} className="text-amber-500" />
              <span>Identity Profile</span>
            </h3>

            {user ? (
              <div className="space-y-3 text-xs">
                <div>
                  <span className="text-slate-400">Authenticated Name</span>
                  <p className="font-semibold text-slate-800 dark:text-slate-200 mt-0.5">{user.name}</p>
                </div>
                <div>
                  <span className="text-slate-400">Authorized Email</span>
                  <p className="font-semibold text-slate-800 dark:text-slate-200 mt-0.5 font-mono">{user.email}</p>
                </div>
                <div>
                  <span className="text-slate-400">System Role Clearance</span>
                  <p className="mt-1">
                    <span className={`inline-flex rounded-lg px-2 py-0.5 font-bold uppercase tracking-wider text-[9px] ${
                      user.role === 'Admin' 
                        ? 'bg-indigo-500/10 text-indigo-500 border border-indigo-500/20' 
                        : 'bg-brand-500/10 text-brand-500 border border-brand-500/20'
                    }`}>
                      {user.role}
                    </span>
                  </p>
                </div>
              </div>
            ) : (
              <p className="text-xs text-slate-400">No active profile.</p>
            )}
          </div>

          {/* Database Info */}
          <div className="glass-card rounded-2xl p-6 space-y-4">
            <h3 className="text-lg font-bold text-slate-800 dark:text-white flex items-center gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
              <Database size={18} className="text-purple-500" />
              <span>DB Migrations</span>
            </h3>
            <p className="text-[11px] text-slate-500 leading-relaxed">
              Schema modifications utilize SQLAlchemy ORM. Check migrations folder or create Alembic revisions using:
            </p>
            <pre className="bg-slate-900 text-slate-200 p-2.5 rounded-lg text-[10px] font-mono select-all overflow-x-auto border border-slate-800">
              alembic revision --autogenerate -m "description"
            </pre>
          </div>

        </div>
      </div>
    </div>
  );
};

export default SettingsPage;
