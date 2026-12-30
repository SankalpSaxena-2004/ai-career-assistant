import { Check, Copy, Download, Mail, Sparkles } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from '../api';
import AgentTracePanel from './AgentTracePanel';

export default function CoverLetterTab({ selectedResumeId, prefillJob }) {
  const [jobTitle, setJobTitle] = useState(prefillJob?.title || 'Senior AI & Full-Stack Engineer');
  const [company, setCompany] = useState(prefillJob?.company || 'NebulaAI Labs');
  const [hiringManager, setHiringManager] = useState('Hiring Manager');
  const [tone, setTone] = useState('Professional');
  const [jobDescription, setJobDescription] = useState(
    prefillJob?.description ||
      'Architect multi-agent workflows using LangGraph, Python, and FastAPI with a modern React and TypeScript dashboard.'
  );
  const [letter, setLetter] = useState('');
  const [trace, setTrace] = useState([]);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (prefillJob) {
      setJobTitle(prefillJob.title || '');
      setCompany(prefillJob.company || '');
      setJobDescription(prefillJob.description || '');
    }
  }, [prefillJob]);

  const handleGenerate = async (e) => {
    e.preventDefault();
    if (!selectedResumeId) {
      setError('Please upload or load a sample resume in the Resume & Analysis tab first.');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const res = await api.generateCoverLetter({
        resume_id: selectedResumeId,
        job_title: jobTitle,
        company,
        job_description: jobDescription,
        tone,
        hiring_manager: hiringManager,
      });
      setLetter(res.cover_letter || '');
      setTrace(res.agent_trace || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(letter);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleDownload = () => {
    const blob = new Blob([letter], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Cover_Letter_${company.replace(/\s+/g, '_')}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">AI Cover Letter Generator</h2>
        <p className="text-sm text-slate-400">
          CoverLetterAgent crafts tailored cover letters aligned with your resume and target job description.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <form onSubmit={handleGenerate} className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1">Target Role</label>
              <input
                type="text"
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                required
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1">Company</label>
              <input
                type="text"
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                required
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1">Hiring Manager</label>
              <input
                type="text"
                value={hiringManager}
                onChange={(e) => setHiringManager(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1">Tone</label>
              <select
                value={tone}
                onChange={(e) => setTone(e.target.value)}
                className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
              >
                <option value="Professional">Professional</option>
                <option value="Enthusiastic">Enthusiastic</option>
                <option value="Concise">Concise</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1">Job Description</label>
            <textarea
              rows={6}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              required
              className="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white focus:outline-none focus:border-indigo-500"
            />
          </div>

          {error && <p className="text-xs text-rose-400">{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className="w-full inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition cursor-pointer disabled:opacity-50"
          >
            <Sparkles className="w-4 h-4" />
            {loading ? 'Generating Cover Letter...' : 'Generate Tailored Cover Letter'}
          </button>
        </form>

        <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-5 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-white flex items-center gap-2">
              <Mail className="w-4 h-4 text-indigo-400" />
              Generated Cover Letter
            </h3>
            {letter && (
              <div className="flex items-center gap-2">
                <button
                  onClick={handleCopy}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 cursor-pointer"
                >
                  {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  {copied ? 'Copied' : 'Copy'}
                </button>
                <button
                  onClick={handleDownload}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 cursor-pointer"
                >
                  <Download className="w-3.5 h-3.5" />
                  Download
                </button>
              </div>
            )}
          </div>
          <textarea
            value={letter}
            onChange={(e) => setLetter(e.target.value)}
            placeholder="Your tailored cover letter will appear here. You can also edit it directly before copying or downloading."
            rows={15}
            className="w-full flex-1 px-3.5 py-3 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-200 leading-relaxed focus:outline-none focus:border-indigo-500"
          />
        </div>
      </div>

      <AgentTracePanel trace={trace} />
    </div>
  );
}
