import { CheckCircle2, FileText, Trash2, UploadCloud, AlertCircle, Sparkles } from 'lucide-react';
import { useRef, useState } from 'react';
import { api } from '../api';
import AgentTracePanel from './AgentTracePanel';

const SAMPLE_RESUME_TEXT = `Alex Rivera
alex.rivera@example.com | +1-555-019-2834 | github.com/alexrivera | linkedin.com/in/alexrivera

Summary
Senior Full-Stack & AI Engineer with 5+ years of experience building scalable Python, FastAPI, React, and LangGraph applications.

Skills
Python, FastAPI, React, TypeScript, LangGraph, LangChain, PostgreSQL, Docker, AWS, Git, Pytest, CI/CD

Experience
Lead Software Engineer, Acme AI (2022 - Present)
- Architected multi-agent RAG workflows with LangGraph and FastAPI, reducing latency by 42% for 50,000+ users.
- Built responsive React & TypeScript dashboards with 95% automated test coverage.

Software Engineer, CloudPulse (2020 - 2022)
- Developed REST APIs in Python and PostgreSQL serving 10M+ monthly requests.
- Automated CI/CD pipelines with Docker and GitHub Actions, cutting deploy time by 50%.

Education
B.S. in Computer Science
`;

export default function ResumeTab({ resumes, selectedResumeId, setSelectedResumeId, onRefresh }) {
  const fileInputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [trace, setTrace] = useState([]);

  const selected = resumes.find((r) => r.id === selectedResumeId) || resumes[0] || null;

  const handleFile = async (file) => {
    if (!file) return;
    setUploading(true);
    setError('');
    try {
      const res = await api.uploadResume(file);
      setTrace(res.agent_trace || []);
      setSelectedResumeId(res.id);
      await onRefresh();
    } catch (e) {
      setError(e.message);
    } finally {
      setUploading(false);
    }
  };

  const handleLoadSample = async () => {
    const blob = new Blob([SAMPLE_RESUME_TEXT], { type: 'text/plain' });
    const file = new File([blob], 'Alex_Rivera_Resume.txt', { type: 'text/plain' });
    await handleFile(file);
  };

  const handleDelete = async (id) => {
    await api.deleteResume(id);
    await onRefresh();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Resume Upload & AI Analysis</h2>
          <p className="text-sm text-slate-400">
            Upload PDF, DOCX, or TXT. Our LangGraph ResumeAnalyzerAgent extracts skills, impact metrics, and gaps.
          </p>
        </div>
        <button
          onClick={handleLoadSample}
          disabled={uploading}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-medium border border-slate-700 transition cursor-pointer"
        >
          <Sparkles className="w-4 h-4 text-cyan-400" />
          Load Sample Resume
        </button>
      </div>

      {/* Dropzone */}
      <div
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          handleFile(e.dataTransfer.files?.[0]);
        }}
        onClick={() => fileInputRef.current?.click()}
        className="border-2 border-dashed border-slate-700 hover:border-indigo-500/70 rounded-2xl p-8 text-center bg-slate-900/50 cursor-pointer transition"
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.txt,.md"
          className="hidden"
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
        <UploadCloud className="w-10 h-10 text-indigo-400 mx-auto mb-3" />
        <p className="text-sm font-medium text-slate-200">
          {uploading ? 'Analyzing resume with LangGraph agents...' : 'Click to upload or drag & drop your resume'}
        </p>
        <p className="text-xs text-slate-500 mt-1">Supports PDF, DOCX, TXT, MD</p>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      {resumes.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {resumes.map((r) => (
            <div
              key={r.id}
              onClick={() => setSelectedResumeId(r.id)}
              className={`flex items-center gap-2 px-3.5 py-2 rounded-xl text-sm border cursor-pointer transition ${
                selected?.id === r.id
                  ? 'bg-indigo-600/20 border-indigo-500/50 text-indigo-200'
                  : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              <FileText className="w-4 h-4" />
              <span className="truncate max-w-[180px]">{r.filename}</span>
              <span className="text-xs px-1.5 py-0.5 rounded bg-slate-800 text-emerald-400 font-semibold">
                {r.analysis?.overall_score ?? 0}
              </span>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  handleDelete(r.id);
                }}
                className="text-slate-500 hover:text-rose-400 ml-1"
                title="Delete resume"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      )}

      {selected && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Score & Profile Card */}
          <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-6 space-y-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs uppercase tracking-wider text-slate-400">Resume Score</p>
                <p className="text-4xl font-bold text-white mt-1">
                  {selected.analysis?.overall_score ?? 0}
                  <span className="text-lg text-slate-500">/100</span>
                </p>
              </div>
              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                {selected.analysis?.seniority_level}
              </span>
            </div>

            <p className="text-sm text-slate-300 leading-relaxed">{selected.analysis?.summary}</p>

            <div className="pt-3 border-t border-slate-800 space-y-1.5 text-xs text-slate-400">
              <div>
                <strong className="text-slate-200">Candidate:</strong> {selected.parsed?.name}
              </div>
              {selected.parsed?.email && (
                <div>
                  <strong className="text-slate-200">Email:</strong> {selected.parsed.email}
                </div>
              )}
              <div>
                <strong className="text-slate-200">Word Count:</strong> {selected.parsed?.word_count}
              </div>
              <div>
                <strong className="text-slate-200">Quantified Metrics:</strong>{' '}
                {selected.parsed?.quantified_achievements_count}
              </div>
            </div>
          </div>

          {/* Strengths, Gaps, Skills */}
          <div className="lg:col-span-2 rounded-2xl bg-slate-900/80 border border-slate-800 p-6 space-y-6">
            <div>
              <h3 className="text-sm font-semibold text-slate-200 mb-2.5">Detected Skills</h3>
              <div className="flex flex-wrap gap-2">
                {(selected.parsed?.skills || []).map((skill) => (
                  <span
                    key={skill}
                    className="px-2.5 py-1 rounded-lg bg-cyan-500/10 border border-cyan-500/20 text-cyan-300 text-xs font-medium"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-emerald-500/5 border border-emerald-500/20">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-emerald-400 mb-2">
                  Key Strengths
                </h4>
                <ul className="space-y-2 text-xs text-slate-300">
                  {(selected.analysis?.strengths || []).map((s, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0 mt-0.5" />
                      <span>{s}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="p-4 rounded-xl bg-amber-500/5 border border-amber-500/20">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-amber-400 mb-2">
                  Improvement Opportunities
                </h4>
                <ul className="space-y-2 text-xs text-slate-300">
                  {(selected.analysis?.improvement_areas || []).map((g, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <AlertCircle className="w-3.5 h-3.5 text-amber-400 shrink-0 mt-0.5" />
                      <span>{g}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            <div>
              <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                Recommended Target Roles
              </h4>
              <div className="flex flex-wrap gap-2">
                {(selected.analysis?.recommended_roles || []).map((role) => (
                  <span
                    key={role}
                    className="px-3 py-1 rounded-full bg-indigo-500/15 border border-indigo-500/30 text-indigo-300 text-xs font-medium"
                  >
                    {role}
                  </span>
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
