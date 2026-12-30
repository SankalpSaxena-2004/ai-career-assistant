import { CheckCircle2, Cpu } from 'lucide-react';

export default function AgentTracePanel({ trace }) {
  if (!trace || trace.length === 0) return null;

  return (
    <div className="rounded-2xl bg-slate-900/80 border border-slate-800 p-4 mt-4">
      <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-indigo-400 mb-3">
        <Cpu className="w-4 h-4" />
        LangGraph Agent Execution Trace
      </div>
      <div className="space-y-2.5">
        {trace.map((step, idx) => (
          <div
            key={idx}
            className="flex items-start justify-between gap-3 p-2.5 rounded-xl bg-slate-950/70 border border-slate-800/80 text-xs"
          >
            <div className="flex items-start gap-2.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold text-slate-200">{step.agent}</span>
                <p className="text-slate-400 mt-0.5">{step.summary}</p>
              </div>
            </div>
            <span className="text-slate-500 font-mono shrink-0">{step.duration_ms}ms</span>
          </div>
        ))}
      </div>
    </div>
  );
}
