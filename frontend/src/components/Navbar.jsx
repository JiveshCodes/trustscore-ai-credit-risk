import React, { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Sun, Moon, LogOut, Shield, User as UserIcon } from 'lucide-react';


const Navbar = () => {
  const { user, logout, currency, setCurrency, language, setLanguage, t } = useAuth();
  const location = useLocation();
  const [theme, setTheme] = useState(localStorage.getItem('theme') || 'light');

  // Dynamic route translation lookups
  const pageTitleKey = {
    '/':          'dashboard',
    '/customers': 'customers',
    '/evaluate':  'evaluate',
    '/history':   'history',
    '/xai':       'xai',
    '/analytics': 'analytics',
    '/reports':   'reports',
    '/settings':  'settings',
  }[location.pathname] || 'dashboard';

  const pageTitle = location.pathname === '/guide' ? 'Knowledge Base & Architecture' : t(pageTitleKey);


  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  }, [theme]);

  const toggleTheme = () => setTheme(theme === 'dark' ? 'light' : 'dark');

  const getInitials = (name) => {
    if (!name) return 'U';
    return name.split(' ').map(n => n[0]).join('').toUpperCase().substring(0, 2);
  };

  return (
    <header className="sticky top-0 z-30 flex h-16 w-full items-center justify-between border-b border-indigo-200/80 dark:border-slate-800/80 bg-gradient-to-r from-white/95 via-indigo-50/75 to-purple-50/80 px-6 backdrop-blur-2xl dark:from-slate-900/85 dark:via-slate-900/80 dark:to-slate-950/85 transition-all duration-300 shadow-[0_4px_30px_rgba(99,102,241,0.06)] dark:shadow-[0_4px_25px_rgba(0,0,0,0.4)]">
      <div className="flex items-center gap-3">
        <div className="h-2.5 w-2.5 rounded-full bg-gradient-to-r from-brand-500 via-orange-500 to-purple-500 animate-pulse shadow-sm shadow-brand-500/50" />
        <h2 className="text-lg font-black tracking-tight bg-gradient-to-r from-slate-900 via-brand-600 to-indigo-600 dark:from-white dark:via-brand-300 dark:to-indigo-300 bg-clip-text text-transparent">
          {pageTitle}
        </h2>
      </div>

      <div className="flex items-center gap-3">
        {/* Language selector */}
        <div className="relative">
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            className="bg-gradient-to-r from-white via-indigo-50/50 to-white dark:from-slate-900 dark:to-slate-900 border border-indigo-200/80 dark:border-slate-800 text-xs font-extrabold px-3.5 py-2 rounded-xl outline-none text-indigo-950 dark:text-slate-100 cursor-pointer focus:border-brand-500 focus:ring-2 focus:ring-brand-500/20 shadow-sm transition-all"
          >
            <option value="EN" className="bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-bold">EN</option>
            <option value="ES" className="bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-bold">ES</option>
            <option value="FR" className="bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-bold">FR</option>
            <option value="HI" className="bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-bold">HI</option>
          </select>
        </div>

        {/* Currency Dropdown Selector */}
        <div className="relative">
          <select
            value={currency}
            onChange={(e) => setCurrency(e.target.value)}
            className="bg-gradient-to-r from-white via-purple-50/50 to-white dark:from-slate-900 dark:to-slate-900 border border-indigo-200/80 dark:border-slate-800 text-xs font-extrabold px-3.5 py-2 rounded-xl outline-none text-indigo-950 dark:text-slate-100 cursor-pointer focus:border-brand-500 focus:ring-2 focus:ring-brand-500/20 shadow-sm transition-all"
          >
            <option value="USD" className="bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-bold">USD ($)</option>
            <option value="EUR" className="bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-bold">EUR (€)</option>
            <option value="GBP" className="bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-bold">GBP (£)</option>
            <option value="INR" className="bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-bold">INR (₹)</option>
          </select>
        </div>

        {/* Theme Toggle Button */}
        <button
          onClick={toggleTheme}
          className="rounded-xl border border-indigo-200/80 dark:border-slate-800/80 p-2.5 bg-gradient-to-br from-indigo-50 to-purple-50 dark:from-slate-900 dark:to-slate-900 text-indigo-700 hover:bg-gradient-to-r hover:from-brand-500 hover:to-orange-500 hover:text-white dark:text-slate-300 dark:hover:from-brand-500 dark:hover:to-orange-500 dark:hover:text-white transition-all duration-200 shadow-sm"
          aria-label="Toggle Theme"
        >
          {theme === 'dark' ? <Sun size={18} className="text-amber-400 animate-spin-slow" /> : <Moon size={18} className="text-indigo-600 group-hover:text-white" />}
        </button>

        {/* User Card */}
        {user && (
          <div className="flex items-center gap-3 border-l border-indigo-200/80 pl-4 dark:border-slate-800/80">
            <div className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-tr from-brand-500 via-indigo-600 to-purple-600 font-black text-white shadow-lg shadow-brand-500/25">
                {getInitials(user.name)}
              </div>
              <div className="hidden md:flex flex-col text-left">
                <span className="text-sm font-extrabold text-indigo-950 dark:text-white leading-tight">
                  {user.name}
                </span>
                <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  {user.role === 'Admin' ? (
                    <span className="flex items-center gap-1 text-purple-600 dark:text-purple-400 font-black">
                      <Shield size={11} /> Admin
                    </span>
                  ) : (
                    <span className="flex items-center gap-1 text-brand-600 dark:text-brand-400 font-black">
                      <UserIcon size={11} /> Loan Officer
                    </span>
                  )}
                </span>
              </div>
            </div>

            {/* Logout Button */}
            <button
              onClick={logout}
              className="rounded-xl border border-rose-200/60 hover:border-rose-400 p-2 text-rose-500 hover:bg-rose-500 hover:text-white dark:border-slate-800 dark:hover:border-rose-500/40 dark:hover:bg-rose-500/20 transition-all duration-200 shadow-sm"
              title="Logout"
            >
              <LogOut size={16} />
            </button>
          </div>
        )}
      </div>
    </header>
  );
};

export default Navbar;
