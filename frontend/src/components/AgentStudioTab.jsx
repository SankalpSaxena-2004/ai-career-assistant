import { ArrowRight, Cpu, Play } from 'lucide-react';
import { useState } from 'react';
import { api } from '../api';
import AgentTracePanel from './AgentTracePanel';

const GRAPH_NODES = [
  'SupervisorAgent',
  'ResumeAnalyzerAgent',
  'JobSearchAgent',
  'JobMatcherAgent',
  'ATSOptimizerAgent',
  'CoverLetterAgent',
];

export default function AgentStudioTab({ selectedResumeId, recentRuns, onRefresh }) {
  const [query, setQuery] = useState('AI Full-Stack Engineer');
  const [tone, setTone] = useState('Professional');
  const [running, setRunning] = useState(false);
  const [output, setOutput] = useState(null);
  const [error, setError] = useState('');

  const handleRunPipeline = async (e) => {
    e.preventDefault();
    if (!selectedResumeId) {
      setError('Please upload or load a sample resume in the Resume & Analysis tab first.');
      return;
    }
    setRunning(true);
    setError('');
    try {
      const res = await api.runFullPipeline({
        resume_id: selectedResumeId,
        query,
        remote_only: true,
        tone,
      });
      setOutput(res);
      await onRefresh();
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">LangGraph Multi-Agent Studio</h2>
        <p className="text-sm text-slate-400">
          Execute all 6 collaborating AI agents in a single end-to-end LangGraph StateGraph pipeline.
        </p>
      </div>

      {/* Visual Pipeline Diagram */}
      <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5 overflow-x-auto">
        <div className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3 flex items-center gap-2">
          <Cpu className="w-4 h-4 text-indigo-400" />
          LangGraph StateGraph Topology
        </div>
        <div className="flex items-center gap-2 min-w-max">
          {GRAPH_NODES.map((node, idx) => (
            <div key={node} className="flex items-center gap-2">
              <div className="px-3.5 py-2 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-xs font-semibold text-indigo-200">
                {node}
              </div>
              {idx < GRAPH_NODES.length - 1 && <ArrowRight className="w-4 h-4 text-slate-600" />}
            </div>
          ))}
        </div>
      </div>

      <form
        onSubmit={handleRunPipeline}
        className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5 flex flex-col sm:flex-row gap-3 items-stretch sm:items-end"
      >
        <div className="flex-1">
          <label className="block text-xs font-medium text-slate-400 mb-1">Target Role Query</label>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            required
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-400 mb-1">Cover Letter Tone</label>
          <select
            value={tone}
            onChange={(e) => setTone(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
          >
            <option value="Professional">Professional</option>
            <option value="Enthusiastic">Enthusiastic</option>
            <option value="Concise">Concise</option>
          </select>
        </div>
        <button
          type="submit"
          disabled={running}
          className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 text-white text-sm font-semibold cursor-pointer disabled:opacity-50"
        >
          <Play className="w-4 h-4" />
          {running ? 'Executing Agents...' : 'Run Full Pipeline'}
        </button>
      </form>

      {error && <p className="text-xs text-rose-400">{error}</p>}

      {output && (
        <div className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800">
              <p className="text-xs text-slate-400">Resume Score</p>
              <p className="text-2xl font-bold text-white mt-1">
                {output.resume_analysis?.overall_score ?? 0}/100
              </p>
            </div>
            <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800">
              <p className="text-xs text-slate-400">Top Job Match</p>
              <p className="text-lg font-bold text-cyan-300 mt-1 truncate">
                {output.job_matches?.[0]?.title || 'N/A'} ({output.job_matches?.[0]?.match_score || 0}%)
              </p>
            </div>
            <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800">
              <p className="text-xs text-slate-400">ATS Compatibility</p>
              <p className="text-2xl font-bold text-emerald-400 mt-1">
                {output.ats_report?.ats_score ?? 0}%
              </p>
            </div>
          </div>

          <AgentTracePanel trace={output.agent_trace} />
        </div>
      )}

      {recentRuns?.length > 0 && (
        <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5">
          <h3 className="text-sm font-semibold text-white mb-3">Recent Agent Workflow Runs</h3>
          <div className="space-y-2">
            {recentRuns.slice(0, 6).map((run) => (
              <div
                key={run.id}
                className="flex items-center justify-between text-xs p-2.5 rounded-xl bg-slate-950/70 border border-slate-800"
              >
                <div>
                  <span className="font-semibold text-indigo-300">{run.workflow_name}</span>
                  <span className="text-slate-400 ml-2">— {run.input_summary}</span>
                </div>
                <span className="text-slate-500">{run.trace?.length || 0} agents</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
