import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Download, Calendar, Filter, AlertCircle, FileSpreadsheet, ShieldCheck, UserCheck, Lock } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const PredictionHistory = () => {
  const { formatCurrency, lenderProfile } = useAuth();
  const [activeTab, setActiveTab] = useState('history'); // 'history' | 'audit'
  const [history, setHistory] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [auditLoading, setAuditLoading] = useState(false);
  const [filter, setFilter] = useState('');
  const [error, setError] = useState('');
  const [pdfError, setPdfError] = useState('');

  const fetchHistory = async (riskCat = '') => {
    try {
      const url = riskCat ? `/api/v1/predictions/history?risk_category=${riskCat}` : '/api/v1/predictions/history';
      const res = await axios.get(url);
      setHistory(res.data);
    } catch (err) {
      console.error(err);
      setError('Failed to fetch prediction history log.');
    } finally {
      setLoading(false);
    }
  };

  const fetchAuditLogs = async () => {
    setAuditLoading(true);
    try {
      const res = await axios.get('/api/v1/predictions/audit-logs');
      setAuditLogs(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setAuditLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory(filter);
  }, [filter]);

  useEffect(() => {
    if (activeTab === 'audit') {
      fetchAuditLogs();
    }
  }, [activeTab]);

  const handleDownloadPDF = async (appId) => {
    try {
      const response = await axios({
        url: `/api/v1/reports/${appId}/pdf?lender_name=${encodeURIComponent(lenderProfile.name)}&lender_type=${encodeURIComponent(lenderProfile.type)}`,
        method: 'GET',
        responseType: 'blob',
      });
      const fileURL = window.URL.createObjectURL(new Blob([response.data]));
      const fileLink = document.createElement('a');
      fileLink.href = fileURL;
      fileLink.setAttribute('download', `credit_report_application_${appId}.pdf`);
      document.body.appendChild(fileLink);
      fileLink.click();
      fileLink.remove();
    } catch (err) {
      console.error(err);
      setPdfError(`Failed to download PDF for application #${appId}.`);
    }
  };

  const getBadgeStyleClass = (prediction) => {
    if (prediction === 'Low Risk') return 'badge-low';
    if (prediction === 'Medium Risk') return 'badge-medium';
    if (prediction === 'High Risk') return 'badge-high';
    return 'badge-pending';
  };

  return (
  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 rounded-3xl bg-gradient-to-r from-white/90 via-indigo-50/60 to-purple-50/60 dark:from-slate-900/90 dark:via-indigo-950/40 dark:to-purple-950/40 border border-white/80 dark:border-white/10 backdrop-blur-xl shadow-card">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-black uppercase tracking-widest bg-gradient-to-r from-brand-500/15 via-purple-500/15 to-pink-500/15 text-brand-600 dark:text-brand-400 border border-brand-500/30">
              <FileSpreadsheet size={14} className="text-brand-500 animate-pulse" />
              Registry & Compliance
            </span>
          </div>
          <h1 className="text-3xl font-black tracking-tight bg-gradient-to-r from-slate-900 via-brand-600 to-purple-600 dark:from-white dark:via-brand-300 dark:to-purple-300 bg-clip-text text-transparent">
            Evaluation & Regulatory Audit Logs
          </h1>
          <p className="text-sm font-medium text-slate-600 dark:text-slate-300 mt-1">
            Historical registry of credit evaluations and regulatory decision logs with cryptographic model signatures.
          </p>
        </div>

        {/* Tab Switcher */}
        <div className="flex items-center bg-white/80 dark:bg-slate-950/80 p-1.5 rounded-2xl border border-slate-200/80 dark:border-slate-800 shadow-sm self-start sm:self-auto">
          <button
            onClick={() => setActiveTab('history')}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-extrabold transition-all duration-200 ${
              activeTab === 'history'
                ? 'bg-gradient-to-r from-brand-600 via-indigo-600 to-purple-600 text-white shadow-lg shadow-brand-500/25 scale-102'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-900/60'
            }`}
          >
            <FileSpreadsheet size={14} />
            <span>Evaluation History</span>
          </button>
          <button
            onClick={() => setActiveTab('audit')}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-extrabold transition-all duration-200 ${
              activeTab === 'audit'
                ? 'bg-gradient-to-r from-brand-600 via-indigo-600 to-purple-600 text-white shadow-lg shadow-brand-500/25 scale-102'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-900/60'
            }`}
          >
            <ShieldCheck size={14} />
            <span>Regulatory Audit Trail</span>
          </button>
        </div>
      </div>

      {pdfError && (
        <div className="rounded-2xl bg-amber-500/15 border border-amber-500/30 p-4 text-amber-600 dark:text-amber-400 flex items-center gap-3 text-xs font-bold shadow-sm animate-shake">
          <AlertCircle size={18} />
          <span>{pdfError}</span>
          <button onClick={() => setPdfError('')} className="ml-auto text-amber-400 hover:text-amber-600">✕</button>
        </div>
      )}

      {error && (
        <div className="rounded-2xl bg-rose-500/15 border border-rose-500/30 p-4 text-rose-600 dark:text-rose-400 flex items-center gap-3 text-xs font-bold shadow-sm animate-shake">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {activeTab === 'history' ? (
        <>
          {/* Filter Controls */}
          <div className="flex justify-end">
            <div className="flex items-center gap-2">
              <Filter size={14} className="text-brand-500" />
              <select
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                className="bg-white/90 dark:bg-slate-900/90 border border-slate-200/80 dark:border-slate-800 text-xs font-extrabold px-4 py-2.5 rounded-2xl outline-none text-slate-900 dark:text-white transition-all focus:border-brand-500 focus:ring-4 focus:ring-brand-500/20 shadow-sm cursor-pointer"
              >
                <option value="" className="text-slate-900 dark:text-white font-bold">All Risk Ratings</option>
                <option value="Low Risk" className="text-slate-900 dark:text-white font-bold">Low Risk</option>
                <option value="Medium Risk" className="text-slate-900 dark:text-white font-bold">Medium Risk</option>
                <option value="High Risk" className="text-slate-900 dark:text-white font-bold">High Risk</option>
              </select>
            </div>
          </div>

          <div className="glass-card rounded-3xl p-7 border-t-4 border-t-brand-500 shadow-card animate-fade-in transition-all duration-200">
            {loading ? (
              <div className="flex flex-col items-center justify-center py-16 gap-3">
                <div className="h-7 w-7 animate-spin rounded-full border-2 border-brand-500 border-t-transparent"></div>
                <p className="text-xs text-slate-400">Loading evaluation history...</p>
              </div>
            ) : history.length === 0 ? (
              <div className="text-center py-16 text-sm text-slate-400 font-medium">
                No evaluations found in database history log.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse text-sm">
                  <thead>
                    <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500 dark:text-slate-400 font-extrabold uppercase tracking-wider text-[11px] pb-3">
                      <th className="pb-3.5 pr-4">Evaluation Date</th>
                      <th className="pb-3.5 px-4">Applicant Name</th>
                      <th className="pb-3.5 px-4">Loan Amount</th>
                      <th className="pb-3.5 px-4">Duration</th>
                      <th className="pb-3.5 px-4">Purpose</th>
                      <th className="pb-3.5 px-4">Risk Rating</th>
                      <th className="pb-3.5 pl-4 text-right">PDF Report</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-850">
                    {history.map((h) => (
                      <tr key={h.id} className="text-slate-800 dark:text-slate-100 font-medium hover:bg-brand-500/5 dark:hover:bg-brand-500/10 transition-colors">
                        <td className="py-3.5 pr-4 flex items-center gap-2 font-mono text-[11px] text-slate-500 dark:text-slate-400 font-bold">
                          <Calendar size={12} className="text-brand-500" />
                          {new Date(h.created_at).toLocaleDateString()} {new Date(h.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </td>
                        <td className="py-3.5 px-4 font-extrabold text-slate-900 dark:text-white text-base">
                          {h.customer ? h.customer.name : 'Unknown Profile'}
                        </td>
                        <td className="py-3.5 px-4 font-bold text-slate-900 dark:text-white">{formatCurrency(h.loan_amount)}</td>
                        <td className="py-3.5 px-4 font-bold text-slate-800 dark:text-slate-200">{h.loan_duration_months} M</td>
                        <td className="py-3.5 px-4 font-bold text-slate-800 dark:text-slate-200">{h.loan_purpose}</td>
                        <td className="py-3.5 px-4">
                          <span className={getBadgeStyleClass(h.prediction)}>
                            {h.prediction}
                          </span>
                        </td>
                        <td className="py-3.5 pl-4 text-right">
                          <button
                            onClick={() => handleDownloadPDF(h.id)}
                            className="rounded-xl border border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-900 p-2 text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-250 inline-flex items-center gap-1 transition-colors"
                            title="Download Evaluation Sheet"
                          >
                            <Download size={14} />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      ) : (
        /* AUDIT TRAIL TAB */
        <div className="glass-card rounded-2xl p-6 animate-fade-in space-y-4">
          <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-4">
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <ShieldCheck size={18} className="text-emerald-500" />
                FCRA / SR 11-7 Regulatory Decision Audit Log
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">
                Cryptographically signed ledger of model evaluations, active ML model identifiers, and role-based actions.
              </p>
            </div>
          </div>

          {auditLoading ? (
            <div className="flex flex-col items-center justify-center py-16 gap-3">
              <div className="h-7 w-7 animate-spin rounded-full border-2 border-brand-500 border-t-transparent"></div>
              <p className="text-xs text-slate-400">Loading audit ledger...</p>
            </div>
          ) : auditLogs.length === 0 ? (
            <div className="text-center py-16 text-sm text-slate-400 font-medium">
              No audit entries recorded yet.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-100 dark:border-slate-800 text-slate-450 dark:text-slate-500 font-bold uppercase tracking-wider text-[10px] pb-3">
                    <th className="py-3 px-3">Audit Event ID</th>
                    <th className="py-3 px-3">Timestamp</th>
                    <th className="py-3 px-3">Actor & Role</th>
                    <th className="py-3 px-3">Model Version Signature</th>
                    <th className="py-3 px-3">Action Type</th>
                    <th className="py-3 px-3">Applicant & Decision</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-150/50 dark:divide-slate-800/40">
                  {auditLogs.map((log) => (
                    <tr key={log.id} className="hover:bg-slate-50 dark:hover:bg-slate-900/50">
                      <td className="py-3 px-3 font-mono font-bold text-slate-600 dark:text-slate-300">
                        AUDIT-{String(log.id).padStart(5, '0')}
                      </td>
                      <td className="py-3 px-3 font-mono text-slate-400">
                        {new Date(log.timestamp).toLocaleString()}
                      </td>
                      <td className="py-3 px-3">
                        <div className="font-semibold text-slate-800 dark:text-white">{log.actor_email}</div>
                        <span className="text-[10px] text-slate-400 uppercase font-bold">{log.actor_role}</span>
                      </td>
                      <td className="py-3 px-3">
                        <span className="inline-flex items-center gap-1 font-mono text-[10px] font-bold px-2 py-1 rounded bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                          <Lock size={10} />
                          {log.model_version}
                        </span>
                      </td>
                      <td className="py-3 px-3 font-bold text-brand-600 dark:text-brand-400">
                        {log.action_type}
                      </td>
                      <td className="py-3 px-3">
                        <div className="font-semibold text-slate-800 dark:text-white">{log.details?.customer_name}</div>
                        <div className="text-[11px] text-slate-400">
                          Decision: <span className="font-bold text-slate-600 dark:text-slate-300">{log.details?.prediction}</span> (${log.details?.loan_amount?.toLocaleString()})
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default PredictionHistory;
