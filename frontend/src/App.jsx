import { Briefcase, Cpu, FileCheck2, FileText, Kanban, Mail, Sparkles } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from './api';
import AgentStudioTab from './components/AgentStudioTab';
import ATSTab from './components/ATSTab';
import CoverLetterTab from './components/CoverLetterTab';
import JobSearchTab from './components/JobSearchTab';
import ResumeTab from './components/ResumeTab';
import Sidebar from './components/Sidebar';
import TrackerTab from './components/TrackerTab';

export default function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [stats, setStats] = useState(null);
  const [resumes, setResumes] = useState([]);
  const [selectedResumeId, setSelectedResumeId] = useState(null);
  const [applications, setApplications] = useState([]);
  const [prefillJob, setPrefillJob] = useState(null);

  const refreshAll = async () => {
    try {
      const [s, r, a] = await Promise.all([
        api.getStats(),
        api.listResumes(),
        api.listApplications('All'),
      ]);
      setStats(s);
      setResumes(r);
      setApplications(a);
      if (r.length > 0 && !selectedResumeId) {
        setSelectedResumeId(r[0].id);
      }
    } catch (e) {
      console.error('Failed to load dashboard data:', e);
    }
  };

  useEffect(() => {
    refreshAll();
  }, []);

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-slate-950 text-slate-100">
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        engineLabel={stats?.engine}
      />

      <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
        {activeTab === 'overview' && (
          <div className="space-y-6">
            <div className="rounded-2xl bg-gradient-to-r from-indigo-600/20 via-slate-900 to-cyan-600/20 border border-indigo-500/30 p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-indigo-500/20 text-indigo-300 text-xs font-semibold mb-2">
                  <Sparkles className="w-3.5 h-3.5" />
                  Multi-Agent Career Command Center
                </div>
                <h2 className="text-2xl sm:text-3xl font-bold text-white">
                  Accelerate Your Next Role with LangGraph AI
                </h2>
                <p className="text-sm text-slate-300 mt-1 max-w-2xl">
                  Upload your resume, discover AI-matched jobs, optimize for ATS systems, generate tailored cover letters, and track every application.
                </p>
              </div>
              <button
                onClick={() => setActiveTab('resume')}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shrink-0 cursor-pointer transition"
              >
                {resumes.length ? 'Manage Resumes' : 'Upload Resume'}
              </button>
            </div>

            {/* KPI Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5">
                <p className="text-xs text-slate-400">Latest Resume Score</p>
                <p className="text-3xl font-bold text-white mt-1">
                  {stats?.latest_resume_score ?? 0}
                  <span className="text-sm text-slate-500">/100</span>
                </p>
              </div>
              <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5">
                <p className="text-xs text-slate-400">Uploaded Resumes</p>
                <p className="text-3xl font-bold text-white mt-1">{stats?.total_resumes ?? 0}</p>
              </div>
              <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5">
                <p className="text-xs text-slate-400">Tracked Applications</p>
                <p className="text-3xl font-bold text-white mt-1">{stats?.total_applications ?? 0}</p>
              </div>
              <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5">
                <p className="text-xs text-slate-400">Avg. Job Match</p>
                <p className="text-3xl font-bold text-cyan-400 mt-1">{stats?.avg_match_score ?? 0}%</p>
              </div>
            </div>

            {/* Quick Actions */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {[
                {
                  tab: 'jobs',
                  icon: Briefcase,
                  title: 'AI Job Search & Match',
                  desc: 'Find relevant roles ranked against your skill profile.',
                },
                {
                  tab: 'ats',
                  icon: FileCheck2,
                  title: 'ATS Keyword Optimizer',
                  desc: 'Check missing keywords and rewrite impact bullets.',
                },
                {
                  tab: 'cover-letter',
                  icon: Mail,
                  title: 'Cover Letter Generator',
                  desc: 'Generate tailored letters in Professional, Enthusiastic, or Concise tones.',
                },
              ].map((card) => {
                const Icon = card.icon;
                return (
                  <button
                    key={card.tab}
                    onClick={() => setActiveTab(card.tab)}
                    className="text-left rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-indigo-500/50 p-5 transition cursor-pointer group"
                  >
                    <Icon className="w-6 h-6 text-indigo-400 mb-3 group-hover:scale-110 transition" />
                    <h3 className="font-semibold text-white">{card.title}</h3>
                    <p className="text-xs text-slate-400 mt-1">{card.desc}</p>
                  </button>
                );
              })}
            </div>

            {/* Application Funnel */}
            {stats?.applications_by_status && (
              <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                    <Kanban className="w-4 h-4 text-cyan-400" />
                    Application Pipeline
                  </h3>
                  <button
                    onClick={() => setActiveTab('tracker')}
                    className="text-xs text-indigo-400 hover:text-indigo-300 cursor-pointer"
                  >
                    Open Tracker →
                  </button>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                  {Object.entries(stats.applications_by_status).map(([status, count]) => (
                    <div key={status} className="p-3 rounded-xl bg-slate-950/70 border border-slate-800 text-center">
                      <div className="text-xl font-bold text-white">{count}</div>
                      <div className="text-xs text-slate-400 mt-0.5">{status}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'resume' && (
          <ResumeTab
            resumes={resumes}
            selectedResumeId={selectedResumeId}
            setSelectedResumeId={setSelectedResumeId}
            onRefresh={refreshAll}
          />
        )}

        {activeTab === 'jobs' && (
          <JobSearchTab
            selectedResumeId={selectedResumeId}
            onSelectForATS={(job) => {
              setPrefillJob(job);
              setActiveTab('ats');
            }}
            onSelectForCoverLetter={(job) => {
              setPrefillJob(job);
              setActiveTab('cover-letter');
            }}
            onApplicationAdded={refreshAll}
          />
        )}

        {activeTab === 'ats' && (
          <ATSTab selectedResumeId={selectedResumeId} prefillJob={prefillJob} />
        )}

        {activeTab === 'cover-letter' && (
          <CoverLetterTab selectedResumeId={selectedResumeId} prefillJob={prefillJob} />
        )}

        {activeTab === 'tracker' && (
          <TrackerTab applications={applications} onRefresh={refreshAll} />
        )}

        {activeTab === 'agents' && (
          <AgentStudioTab
            selectedResumeId={selectedResumeId}
            recentRuns={stats?.recent_agent_runs || []}
            onRefresh={refreshAll}
          />
        )}
      </main>
    </div>
  );
}
