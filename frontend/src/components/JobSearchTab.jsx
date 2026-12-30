import { BookmarkPlus, Briefcase, Check, FileCheck2, Mail, MapPin, Search } from 'lucide-react';
import { useState } from 'react';
import { api } from '../api';
import AgentTracePanel from './AgentTracePanel';

export default function JobSearchTab({
  selectedResumeId,
  onSelectForATS,
  onSelectForCoverLetter,
  onApplicationAdded,
}) {
  const [query, setQuery] = useState('Python FastAPI LangGraph React');
  const [location, setLocation] = useState('');
  const [remoteOnly, setRemoteOnly] = useState(false);
  const [experienceLevel, setExperienceLevel] = useState('Any');
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [trace, setTrace] = useState([]);
  const [savedIds, setSavedIds] = useState({});

  const handleSearch = async (e) => {
    e?.preventDefault();
    setLoading(true);
    try {
      const res = await api.searchJobs({
        query,
        location,
        remote_only: remoteOnly,
        experience_level: experienceLevel,
        resume_id: selectedResumeId || null,
      });
      setJobs(res.jobs || []);
      setTrace(res.agent_trace || []);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveToTracker = async (job) => {
    await api.createApplication({
      job_title: job.title,
      company: job.company,
      location: job.location,
      job_url: job.url || '',
      salary_range: job.salary_range || '',
      status: 'Saved',
      match_score: job.match_score || 0,
      job_description: job.description || '',
    });
    setSavedIds((prev) => ({ ...prev, [job.id]: true }));
    onApplicationAdded?.();
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">AI-Powered Job Search & Matching</h2>
        <p className="text-sm text-slate-400">
          JobSearchAgent & JobMatcherAgent collaborate to find roles and rank them against your uploaded resume.
        </p>
      </div>

      <form
        onSubmit={handleSearch}
        className="rounded-2xl bg-slate-900/80 border border-slate-800 p-4 grid grid-cols-1 md:grid-cols-12 gap-3 items-center"
      >
        <div className="md:col-span-5 relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Role, skills, or keywords..."
            className="w-full pl-10 pr-3 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
          />
        </div>
        <div className="md:col-span-3 relative">
          <MapPin className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder="Location (optional)"
            className="w-full pl-10 pr-3 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
          />
        </div>
        <div className="md:col-span-2">
          <select
            value={experienceLevel}
            onChange={(e) => setExperienceLevel(e.target.value)}
            className="w-full px-3 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
          >
            <option value="Any">Any Level</option>
            <option value="Entry">Entry</option>
            <option value="Mid">Mid</option>
            <option value="Senior">Senior</option>
          </select>
        </div>
        <div className="md:col-span-2 flex items-center justify-end gap-3">
          <label className="flex items-center gap-1.5 text-xs text-slate-300 cursor-pointer">
            <input
              type="checkbox"
              checked={remoteOnly}
              onChange={(e) => setRemoteOnly(e.target.checked)}
              className="rounded accent-indigo-500"
            />
            Remote
          </label>
          <button
            type="submit"
            disabled={loading}
            className="px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition cursor-pointer disabled:opacity-50"
          >
            {loading ? 'Searching...' : 'Search'}
          </button>
        </div>
      </form>

      {jobs.length === 0 && !loading && (
        <div className="rounded-2xl bg-slate-900/50 border border-slate-800 p-10 text-center text-slate-400 text-sm">
          <Briefcase className="w-9 h-9 mx-auto mb-3 text-slate-600" />
          Click <strong>Search</strong> to run the LangGraph JobSearchAgent & JobMatcherAgent.
        </div>
      )}

      <div className="grid grid-cols-1 gap-4">
        {jobs.map((job) => (
          <div
            key={job.id}
            className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5 hover:border-slate-700 transition space-y-3"
          >
            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
              <div>
                <h3 className="text-lg font-semibold text-white">{job.title}</h3>
                <p className="text-sm text-slate-400">
                  {job.company} • {job.location} •{' '}
                  <span className="text-emerald-400 font-medium">{job.salary_range}</span>
                </p>
              </div>
              {typeof job.match_score === 'number' && (
                <div className="px-3.5 py-1.5 rounded-xl bg-indigo-500/15 border border-indigo-500/30 text-center shrink-0">
                  <div className="text-lg font-bold text-indigo-300">{job.match_score}%</div>
                  <div className="text-[10px] uppercase tracking-wider text-indigo-400">AI Match</div>
                </div>
              )}
            </div>

            <p className="text-sm text-slate-300 leading-relaxed">{job.description}</p>
            {job.match_reasoning && (
              <p className="text-xs text-cyan-300 bg-cyan-500/10 border border-cyan-500/20 rounded-xl px-3 py-2">
                {job.match_reasoning}
              </p>
            )}

            <div className="flex flex-wrap gap-1.5">
              {(job.matching_skills || job.skills || []).map((s) => (
                <span
                  key={s}
                  className="px-2 py-0.5 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-xs"
                >
                  {s}
                </span>
              ))}
              {(job.missing_skills || []).map((s) => (
                <span
                  key={s}
                  className="px-2 py-0.5 rounded-md bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs"
                >
                  Missing: {s}
                </span>
              ))}
            </div>

            <div className="flex flex-wrap gap-2 pt-2 border-t border-slate-800/80">
              <button
                onClick={() => onSelectForATS(job)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium cursor-pointer"
              >
                <FileCheck2 className="w-3.5 h-3.5 text-cyan-400" />
                ATS Optimize
              </button>
              <button
                onClick={() => onSelectForCoverLetter(job)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium cursor-pointer"
              >
                <Mail className="w-3.5 h-3.5 text-indigo-400" />
                Cover Letter
              </button>
              <button
                onClick={() => handleSaveToTracker(job)}
                disabled={savedIds[job.id]}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600/20 hover:bg-indigo-600/30 border border-indigo-500/30 text-indigo-300 text-xs font-medium cursor-pointer disabled:opacity-60"
              >
                {savedIds[job.id] ? (
                  <>
                    <Check className="w-3.5 h-3.5 text-emerald-400" />
                    Saved to Tracker
                  </>
                ) : (
                  <>
                    <BookmarkPlus className="w-3.5 h-3.5" />
                    Track Application
                  </>
                )}
              </button>
            </div>
          </div>
        ))}
      </div>

      <AgentTracePanel trace={trace} />
    </div>
  );
}
