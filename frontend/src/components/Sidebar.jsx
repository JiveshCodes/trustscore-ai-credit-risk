import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, Users, FilePlus, History, Settings, Brain, BarChart3, FileText, Shield, BookOpen
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const Sidebar = () => {
  const { user, t, lenderProfile } = useAuth();
  
  const sections = [
    {
      title: t('settings') === 'सिस्टम सेटिंग्स' ? 'मुख्य डेस्क' : 'Core Desk',
      links: [
        { to: '/', label: t('dashboard'), icon: <LayoutDashboard size={16} /> },
        { to: '/customers', label: t('customers'), icon: <Users size={16} /> },
      ]
    },
    {
      title: t('settings') === 'सिस्टम सेटिंग्स' ? 'जोखिम नियंत्रण' : 'Risk Control',
      links: [
        { to: '/evaluate', label: t('evaluate'), icon: <FilePlus size={16} /> },
        { to: '/history', label: t('history'), icon: <History size={16} /> },
      ]
    },
    {
      title: t('settings') === 'सिस्टम सेटिंग्स' ? 'मॉडल विश्लेषण' : 'Model Quant',
      links: [
        { to: '/xai', label: t('xai'), icon: <Brain size={16} /> },
        { to: '/analytics', label: t('analytics'), icon: <BarChart3 size={16} /> },
        { to: '/reports', label: t('reports'), icon: <FileText size={16} /> },
        { to: '/guide', label: 'Knowledge Base', icon: <BookOpen size={16} /> },
      ]
    },
    {
      title: t('settings') === 'सिस्टम सेटिंग्स' ? 'प्लैटफ़ॉर्म' : 'Platform',
      links: [
        { to: '/settings', label: t('settings'), icon: <Settings size={16} /> },
      ]
    }
  ];

  return (
    <aside className="fixed left-0 top-0 z-40 h-screen w-64 flex flex-col border-r border-indigo-200/80 dark:border-slate-800/80 bg-gradient-to-b from-white/95 via-indigo-50/75 to-purple-50/85 dark:from-slate-900/90 dark:via-slate-900/85 dark:to-slate-950/95 text-slate-700 dark:text-slate-400 backdrop-blur-2xl transition-all duration-300 hidden md:flex shadow-[4px_0_30px_rgba(99,102,241,0.08)] dark:shadow-[4px_0_30px_rgba(0,0,0,0.5)]">
      {/* Brand Header */}
      <div className="flex h-16 items-center px-6 border-b border-indigo-200/80 dark:border-slate-800/80 bg-gradient-to-r from-brand-500/10 via-purple-500/10 to-pink-500/5 dark:from-brand-500/5 dark:via-purple-500/5 dark:to-transparent">
        <div className="flex items-center gap-3 w-full overflow-hidden">
          <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-gradient-to-tr from-brand-500 via-indigo-600 to-purple-600 shadow-lg shadow-brand-500/25 flex-shrink-0 animate-pulse-slow">
            <Shield className="text-white" size={16} />
          </div>
          <div className="flex flex-col leading-none overflow-hidden">
            <span className="text-sm font-black tracking-tight bg-gradient-to-r from-slate-900 via-brand-600 to-purple-600 dark:from-white dark:via-brand-300 dark:to-purple-300 bg-clip-text text-transparent uppercase truncate">
              {lenderProfile.name}
            </span>
            <span className="text-[9px] font-extrabold uppercase tracking-widest text-brand-600/80 dark:text-slate-500 mt-1 truncate">
              {lenderProfile.type}
            </span>
          </div>
        </div>
      </div>

      {/* Navigation Groups */}
      <nav className="flex-1 space-y-6 px-4 py-6 overflow-y-auto">
        {sections.map((section, sIdx) => (
          <div key={sIdx} className="space-y-1.5">
            <p className="px-3 text-[10px] font-extrabold uppercase tracking-widest text-indigo-900/60 dark:text-slate-500">
              {section.title}
            </p>
            <div className="space-y-1">
              {section.links.map((link) => (
                <NavLink
                  key={link.to}
                  to={link.to}
                  end={link.to === '/'}
                  className={({ isActive }) =>
                    `group flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-xs font-bold transition-all duration-200 relative ${
                      isActive
                        ? 'bg-gradient-to-r from-brand-600 via-purple-600 to-indigo-600 text-white dark:from-brand-500/20 dark:via-purple-500/15 dark:to-transparent dark:text-brand-300 border-l-4 border-brand-400 dark:border-brand-500 shadow-md shadow-brand-500/25'
                        : 'text-slate-700 dark:text-slate-400 hover:bg-gradient-to-r hover:from-brand-500/15 hover:via-purple-500/10 hover:to-transparent hover:text-brand-700 dark:hover:text-slate-100 border-l-4 border-transparent'
                    }`
                  }
                >
                  {({ isActive }) => (
                    <>
                      <span className={`transition-all flex-shrink-0 ${isActive ? 'text-white dark:text-brand-400 scale-110' : 'text-slate-400 dark:text-slate-500 group-hover:text-brand-500'}`}>
                        {link.icon}
                      </span>
                      <span className="truncate">{link.label}</span>
                    </>
                  )}
                </NavLink>
              ))}
            </div>
          </div>
        ))}
      </nav>

      {/* User Card Info footer */}
      <div className="border-t border-indigo-200/80 dark:border-slate-800/80 p-4 bg-gradient-to-r from-indigo-50/80 via-purple-50/60 to-pink-50/50 dark:bg-slate-950/40 space-y-3">
        <div className="flex items-center gap-3 rounded-xl bg-white/95 dark:bg-slate-900/80 p-3 border border-indigo-200/80 dark:border-slate-800/60 shadow-sm">
          <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-gradient-to-br from-purple-500 to-brand-600 text-white font-black text-xs shadow-md shadow-brand-500/20">
            {user?.name?.charAt(0)?.toUpperCase() || 'U'}
          </div>
          <div className="flex flex-col overflow-hidden">
            <span className="text-xs font-extrabold text-slate-800 dark:text-slate-100 truncate">
              {user?.name || 'Unknown Profile'}
            </span>
            <span className="text-[10px] font-bold uppercase tracking-wider text-brand-600 dark:text-brand-400">
              {user?.role === 'Admin' ? 'System Admin' : 'Risk Officer'}
            </span>
          </div>
        </div>
        <p className="text-center text-[9px] text-slate-400 dark:text-slate-600 font-extrabold tracking-widest uppercase">TrustScore AI • v1.0.0</p>
      </div>
    </aside>
  );
};

export default Sidebar;
