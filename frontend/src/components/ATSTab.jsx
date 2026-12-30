import { CheckCircle2, FileCheck2, Sparkles, XCircle } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from '../api';
import AgentTracePanel from './AgentTracePanel';

export default function ATSTab({ selectedResumeId, prefillJob }) {
  const [jobTitle, setJobTitle] = useState(prefillJob?.title || 'Senior AI & Full-Stack Engineer');
  const [jobDescription, setJobDescription] = useState(
    prefillJob?.description ||
      'We are looking for a Senior Full-Stack Engineer skilled in Python, FastAPI, React, TypeScript, LangGraph, Docker, PostgreSQL, AWS, and CI/CD.'
  );
  const [report, setReport] = useState(null);
  const [trace, setTrace] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (prefillJob) {
      setJobTitle(prefillJob.title || '');
      setJobDescription(prefillJob.description || '');
    }
  }, [prefillJob]);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!selectedResumeId) {
      setError('Please upload or load a sample resume in the Resume & Analysis tab first.');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const res = await api.optimizeATS({
        resume_id: selectedResumeId,
        job_title: jobTitle,
        job_description: jobDescription,
      });
      setReport(res.report);
      setTrace(res.agent_trace || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">ATS Optimization Engine</h2>
        <p className="text-sm text-slate-400">
          ATSOptimizerAgent scores keyword alignment, formatting compliance, and generates high-impact bullet rewrites.
        </p>
      </div>

      <form onSubmit={handleAnalyze} className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5 space-y-4">
        <div>
          <label className="block text-xs font-medium text-slate-400 mb-1.5">Target Job Title</label>
          <input
            type="text"
            value={jobTitle}
            onChange={(e) => setJobTitle(e.target.value)}
            required
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-400 mb-1.5">Job Description</label>
          <textarea
            rows={5}
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            required
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
          />
        </div>
        {error && <p className="text-xs text-rose-400">{error}</p>}
        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition cursor-pointer disabled:opacity-50"
        >
          <FileCheck2 className="w-4 h-4" />
          {loading ? 'Running ATSOptimizerAgent...' : 'Run ATS Optimization'}
        </button>
      </form>

      {report && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-6 space-y-5">
            <div>
              <p className="text-xs uppercase tracking-wider text-slate-400">ATS Compatibility</p>
              <p className="text-4xl font-bold text-white mt-1">
                {report.ats_score}
                <span className="text-lg text-slate-500">%</span>
              </p>
            </div>

            <div>
              <h4 className="text-xs font-semibold uppercase tracking-wider text-emerald-400 mb-2">
                Matched Keywords ({report.matched_keywords?.length || 0})
              </h4>
              <div className="flex flex-wrap gap-1.5">
                {(report.matched_keywords || []).map((k) => (
                  <span
                    key={k}
                    className="px-2 py-0.5 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-xs"
                  >
                    {k}
                  </span>
                ))}
              </div>
            </div>

            <div>
              <h4 className="text-xs font-semibold uppercase tracking-wider text-amber-400 mb-2">
                Missing Keywords ({report.missing_keywords?.length || 0})
              </h4>
              <div className="flex flex-wrap gap-1.5">
                {(report.missing_keywords || []).map((k) => (
                  <span
                    key={k}
                    className="px-2 py-0.5 rounded-md bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs"
                  >
                    {k}
                  </span>
                ))}
                {(report.missing_keywords || []).length === 0 && (
                  <span className="text-xs text-slate-400">All core keywords covered!</span>
                )}
              </div>
            </div>
          </div>

          <div className="lg:col-span-2 rounded-2xl bg-slate-900/80 border border-slate-800 p-6 space-y-6">
            <div>
              <h3 className="text-sm font-semibold text-white mb-3">ATS Formatting & Structure Checks</h3>
              <div className="space-y-2.5">
                {(report.formatting_checks || []).map((chk, idx) => (
                  <div
                    key={idx}
                    className="flex items-start gap-3 p-3 rounded-xl bg-slate-950/70 border border-slate-800"
                  >
                    {chk.passed ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                    ) : (
                      <XCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                    )}
                    <div>
                      <p className="text-xs font-semibold text-slate-200">{chk.check}</p>
                      <p className="text-xs text-slate-400 mt-0.5">{chk.tip}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-cyan-400" />
                AI-Suggested Bullet Rewrites
              </h3>
              <div className="space-y-3">
                {(report.bullet_rewrites || []).map((b, idx) => (
                  <div key={idx} className="p-3.5 rounded-xl bg-indigo-500/5 border border-indigo-500/20">
                    <p className="text-[11px] uppercase tracking-wider text-indigo-400 mb-1">
                      {b.original_focus}
                    </p>
                    <p className="text-sm text-slate-200">{b.improved_bullet}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      <AgentTracePanel trace={trace} />
    </div>
  );
}
