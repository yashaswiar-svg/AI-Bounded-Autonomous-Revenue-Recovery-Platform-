import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  RefreshCw,
  Bot,
  BarChart3,
  Settings as SettingsIcon,
  ShieldAlert,
} from 'lucide-react';

interface SidebarProps {
  isOpen: boolean;
  onClose?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen, onClose }) => {
  const navItems = [
    { name: 'Dashboard', path: '/', icon: LayoutDashboard },
    { name: 'Recovery Cases', path: '/recovery', icon: RefreshCw },
    { name: 'AI Agent', path: '/agent', icon: Bot },
    { name: 'Analytics', path: '/analytics', icon: BarChart3 },
  ];

  const secondaryNavItems = [
    { name: 'Settings', path: '/settings', icon: SettingsIcon },
  ];

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center px-4 py-3 text-sm font-semibold rounded-xl transition-all ${
      isActive
        ? 'bg-white/20 text-white shadow-sm backdrop-blur-xs font-bold'
        : 'text-brand-100 hover:bg-white/10 hover:text-white'
    }`;

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/50 backdrop-blur-xs lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed top-0 left-0 z-50 h-full w-64 bg-brand-600 text-white flex flex-col justify-between transition-transform duration-200 ease-in-out lg:translate-x-0 shadow-lg ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div>
          {/* Logo Header */}
          <div className="h-16 flex items-center px-6 border-b border-brand-500/40">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-white text-brand-600 rounded-xl font-bold text-lg shadow-sm">
                <ShieldAlert className="w-5 h-5 text-brand-600" />
              </div>
              <div>
                <span className="font-extrabold text-white text-lg tracking-tight">
                  REVIVE <span className="text-brand-200 font-extrabold">AI</span>
                </span>
                <p className="text-[10px] font-bold uppercase tracking-wider text-brand-200/80">
                  Revenue Recovery
                </p>
              </div>
            </div>
          </div>

          {/* Primary Nav */}
          <nav className="p-4 space-y-1.5">
            {navItems.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                className={linkClass}
                onClick={onClose}
              >
                <item.icon className="w-5 h-5 mr-3" />
                {item.name}
              </NavLink>
            ))}
          </nav>
        </div>

        {/* Secondary Nav & Environment Notice */}
        <div className="p-4 border-t border-brand-500/40 space-y-3">
          <nav className="space-y-1.5">
            {secondaryNavItems.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                className={linkClass}
                onClick={onClose}
              >
                <item.icon className="w-5 h-5 mr-3" />
                {item.name}
              </NavLink>
            ))}
          </nav>

          <div className="p-3 bg-brand-700/60 rounded-xl border border-brand-500/50 backdrop-blur-xs">
            <div className="flex items-center space-x-2">
              <span className="flex h-2 w-2 relative">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-400"></span>
              </span>
              <span className="text-xs font-bold text-white">
                Demo Environment
              </span>
            </div>
            <p className="text-[11px] text-brand-100 mt-1 leading-snug">
              Simulated payment processing & policy engine
            </p>
          </div>
        </div>
      </aside>
    </>
  );
};
