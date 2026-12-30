import {
  Briefcase,
  Cpu,
  FileCheck2,
  FileText,
  Kanban,
  LayoutDashboard,
  Mail,
  Menu,
  Sparkles,
  X,
} from 'lucide-react';
import { useState } from 'react';

const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'resume', label: 'Resume & Analysis', icon: FileText },
  { id: 'jobs', label: 'AI Job Search', icon: Briefcase },
  { id: 'ats', label: 'ATS Optimizer', icon: FileCheck2 },
  { id: 'cover-letter', label: 'Cover Letter', icon: Mail },
  { id: 'tracker', label: 'App Tracker', icon: Kanban },
  { id: 'agents', label: 'LangGraph Studio', icon: Cpu },
];

export default function Sidebar({ activeTab, setActiveTab, engineLabel }) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleSelect = (id) => {
    setActiveTab(id);
    setMobileOpen(false);
  };

  return (
    <>
      {/* Mobile top bar */}
      <div className="lg:hidden flex items-center justify-between px-4 py-3 bg-slate-900 border-b border-slate-800 sticky top-0 z-30">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-cyan-400 flex items-center justify-center">
            <Sparkles className="w-4 h-4 text-white" />
          </div>
          <span className="font-bold text-base tracking-tight text-white">CareerPilot AI</span>
        </div>
        <button
          onClick={() => setMobileOpen(!mobileOpen)}
          className="p-2 rounded-lg text-slate-300 hover:bg-slate-800"
          aria-label="Toggle Menu"
        >
          {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {/* Sidebar */}
      <aside
        className={`${
          mobileOpen ? 'fixed inset-0 z-40 block' : 'hidden'
        } lg:block lg:w-64 lg:shrink-0 bg-slate-900/95 border-r border-slate-800 flex flex-col justify-between`}
      >
        <div className="p-5">
          <div className="hidden lg:flex items-center gap-3 mb-8">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-indigo-500/20">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="font-bold text-white leading-tight">CareerPilot AI</h1>
              <p className="text-xs text-slate-400">LangGraph Multi-Agent</p>
            </div>
          </div>

          <nav className="space-y-1">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const active = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => handleSelect(item.id)}
                  className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                    active
                      ? 'bg-indigo-600/20 text-indigo-300 border border-indigo-500/30 shadow-sm'
                      : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/70'
                  }`}
                >
                  <Icon className={`w-4 h-4 ${active ? 'text-indigo-400' : 'text-slate-400'}`} />
                  {item.label}
                </button>
              );
            })}
          </nav>
        </div>

        <div className="p-4 m-4 rounded-xl bg-slate-800/60 border border-slate-700/60">
          <div className="flex items-center gap-2 text-xs font-medium text-emerald-400 mb-1">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            Active AI Engine
          </div>
          <p className="text-xs text-slate-300 truncate" title={engineLabel}>
            {engineLabel || 'Built-in Career Engine'}
          </p>
        </div>
      </aside>
    </>
  );
}
