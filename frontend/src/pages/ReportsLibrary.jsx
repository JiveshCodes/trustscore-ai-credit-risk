import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { FileText, Download, Search, Filter, AlertCircle, FileSpreadsheet, RefreshCw } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const ReportsLibrary = () => {
  const { formatCurrency, lenderProfile } = useAuth();
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('');
  const [error, setError] = useState('');
  const [refreshing, setRefreshing] = useState(false);
  const [pdfError, setPdfError] = useState('');

  const fetchReports = async (riskCat = '') => {
    try {
      const url = riskCat ? `/api/v1/predictions/history?risk_category=${riskCat}` : '/api/v1/predictions/history';
      const res = await axios.get(url);
      setReports(res.data);
    } catch (err) {
      console.error(err);
      setError('Failed to fetch credit risk reports.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchReports(filter);
  }, [filter]);

  const handleRefresh = () => {
    setRefreshing(true);
    fetchReports(filter);
  };

  const handleDownloadPDF = async (predId, customerName) => {
    try {
      const res = await axios.get(`/api/v1/reports/${predId}/pdf?lender_name=${encodeURIComponent(lenderProfile.name)}&lender_type=${encodeURIComponent(lenderProfile.type)}`, { responseType: 'blob' });
      const blob = new Blob([res.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `credit_report_${customerName.toLowerCase().replace(/\s+/g, '_')}_${predId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.parentNode.removeChild(link);
    } catch (err) {
      console.error(err);
      setPdfError(`Report generation failed for application #${predId}. Try again.`);
    }
  };

  // Client-side search filtering
  const filteredReports = reports.filter(r => 
    r.customer?.name?.toLowerCase().includes(search.toLowerCase()) ||
    r.loan_purpose?.toLowerCase().includes(search.toLowerCase())
  );

  const getBadgeStyleClass = (pred) => {
    if (pred === 'Low Risk') return 'badge-low';
    if (pred === 'Medium Risk') return 'badge-medium';
    if (pred === 'High Risk') return 'badge-high';
    return 'badge-pending';
  };

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-7 rounded-3xl bg-gradient-to-r from-indigo-100/90 via-purple-100/80 to-pink-100/80 dark:from-slate-900/90 dark:via-indigo-950/40 dark:to-purple-950/40 border border-indigo-200/80 dark:border-white/10 backdrop-blur-xl shadow-[0_10px_30px_rgba(99,102,241,0.12)]">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-black uppercase tracking-widest bg-gradient-to-r from-brand-500/15 via-purple-500/15 to-pink-500/15 text-brand-600 dark:text-brand-400 border border-brand-500/30">
              <FileText size={14} className="text-brand-500 animate-pulse" />
              Document Center
            </span>
          </div>
          <h1 className="text-3xl font-black tracking-tight bg-gradient-to-r from-slate-900 via-brand-600 to-purple-600 dark:from-white dark:via-brand-300 dark:to-purple-300 bg-clip-text text-transparent">
            Reports & Audits Library
          </h1>
          <p className="text-sm font-medium text-slate-600 dark:text-slate-300 mt-1">
            Audit evaluation records, review borrower metrics, and export comprehensive cryptographic PDF credit risk reports.
          </p>
        </div>
        <button
          onClick={handleRefresh}
          disabled={refreshing}
          className="flex items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-brand-600 via-indigo-600 to-purple-600 hover:from-brand-500 hover:to-purple-500 text-white font-black text-xs px-5 py-3 shadow-lg shadow-brand-500/25 uppercase tracking-wider transition-all hover:scale-[1.02] active:scale-95 self-start sm:self-auto"
        >
          <RefreshCw size={15} className={refreshing ? 'animate-spin' : ''} />
          <span>Sync Registry</span>
        </button>
      </div>

      {pdfError && (
        <div className="flex items-center gap-3 rounded-2xl bg-amber-500/15 border border-amber-500/30 p-4 text-xs font-bold text-amber-600 dark:text-amber-400 shadow-sm animate-shake">
          <AlertCircle size={18} />
          <span>{pdfError}</span>
          <button onClick={() => setPdfError('')} className="ml-auto opacity-60 hover:opacity-100">✕</button>
        </div>
      )}

      {error && (
        <div className="flex items-center gap-3 rounded-2xl bg-rose-500/15 border border-rose-500/30 p-4 text-xs font-bold text-rose-600 dark:text-rose-400 shadow-sm animate-shake">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {/* Filter and Search Bar */}
      <div className="flex flex-col sm:flex-row gap-4 items-center justify-between">
        <div className="relative w-full sm:max-w-md">
          <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-brand-500">
            <Search size={18} />
          </span>
          <input
            type="text"
            placeholder="Search report borrower or loan purpose..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-white/90 dark:bg-slate-900/90 border border-slate-200/80 dark:border-slate-800 rounded-2xl pl-11 pr-4 py-3 text-xs font-extrabold outline-none focus:border-brand-500 focus:ring-4 focus:ring-brand-500/20 text-slate-900 dark:text-white shadow-sm transition-all"
          />
        </div>

        <div className="flex gap-2 w-full sm:w-auto">
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="bg-white/90 dark:bg-slate-900/90 border border-slate-200/80 dark:border-slate-800 text-xs font-extrabold px-4 py-3 rounded-2xl outline-none cursor-pointer focus:border-brand-500 focus:ring-4 focus:ring-brand-500/20 text-slate-900 dark:text-white w-full sm:w-auto transition-all shadow-sm"
          >
            <option value="" className="text-slate-900 dark:text-white font-bold">Filter Status (All)</option>
            <option value="Low Risk" className="text-slate-900 dark:text-white font-bold">Low Risk</option>
            <option value="Medium Risk" className="text-slate-900 dark:text-white font-bold">Medium Risk</option>
            <option value="High Risk" className="text-slate-900 dark:text-white font-bold">High Risk</option>
          </select>
        </div>
      </div>

      {/* Main Table */}
      <div className="card-blue rounded-3xl overflow-hidden border-t-4 border-t-brand-500 transition-all duration-200">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse">
            <thead>
              <tr className="border-b-2 border-indigo-200 dark:border-slate-800 bg-gradient-to-r from-indigo-500/15 via-purple-500/15 to-pink-500/15 text-indigo-900 dark:text-indigo-300 font-extrabold uppercase tracking-wider text-[11px]">
                <th className="py-3.5 px-6 text-left">Date Evaluated</th>
                <th className="py-3.5 px-6 text-left">Borrower Name</th>
                <th className="py-3.5 px-6 text-left">Requested Amount</th>
                <th className="py-3.5 px-6 text-left">Term</th>
                <th className="py-3.5 px-6 text-left">Status Rating</th>
                <th className="py-3.5 px-6 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-indigo-100 dark:divide-slate-850">
              {filteredReports.map((r) => (
                <tr key={r.id} className="text-slate-800 dark:text-slate-100 font-medium hover:bg-gradient-to-r hover:from-brand-500/15 hover:via-purple-500/15 hover:to-pink-500/15 transition-all text-xs odd:bg-white/90 even:bg-indigo-50/40 dark:odd:bg-transparent dark:even:bg-slate-900/30">
                  <td className="py-3.5 px-6 font-bold text-slate-500 dark:text-slate-400">
                    {new Date(r.created_at).toLocaleDateString()}
                  </td>
                  <td className="py-3.5 px-6 font-extrabold text-indigo-950 dark:text-white text-sm">
                    {r.customer?.name || 'Unknown Profile'}
                  </td>
                  <td className="py-3.5 px-6 font-bold text-slate-900 dark:text-white">
                    {formatCurrency(r.loan_amount)}
                  </td>
                  <td className="py-3.5 px-6 font-bold text-slate-800 dark:text-slate-200">{r.loan_duration_months} Months</td>
                  <td className="py-3.5 px-6">
                    <span className={getBadgeStyleClass(r.prediction)}>{r.prediction}</span>
                  </td>
                  <td className="py-3.5 px-6 text-right">
                    <button
                      onClick={() => handleDownloadPDF(r.id, r.customer?.name || 'unknown')}
                      className="inline-flex items-center gap-1 bg-slate-100 hover:bg-brand-500 hover:text-white dark:bg-slate-800 dark:hover:bg-brand-500 dark:hover:text-white text-slate-800 dark:text-slate-100 rounded px-3 py-1.5 text-[11px] font-bold tracking-wide transition-all shadow-sm"
                    >
                      <Download size={12} />
                      <span>PDF</span>
                    </button>
                  </td>
                </tr>
              ))}

              {filteredReports.length === 0 && !loading && (
                <tr>
                  <td colSpan={6} className="text-center py-10 text-xs text-slate-400 italic">
                    No evaluated PDF reports found matching search criteria.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ReportsLibrary;
