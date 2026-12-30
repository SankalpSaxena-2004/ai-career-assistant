import { Plus, Trash2 } from 'lucide-react';
import { useState } from 'react';
import { api } from '../api';

const STATUSES = ['All', 'Saved', 'Applied', 'Interviewing', 'Offer', 'Rejected'];

const STATUS_BADGE = {
  Saved: 'bg-slate-700/60 text-slate-200 border-slate-600',
  Applied: 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30',
  Interviewing: 'bg-cyan-500/15 text-cyan-300 border-cyan-500/30',
  Offer: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  Rejected: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
};

export default function TrackerTab({ applications, onRefresh }) {
  const [filter, setFilter] = useState('All');
  const [showAdd, setShowAdd] = useState(false);
  const [form, setForm] = useState({
    job_title: '',
    company: '',
    location: 'Remote',
    salary_range: '',
    status: 'Applied',
    notes: '',
  });

  const filtered =
    filter === 'All' ? applications : applications.filter((a) => a.status === filter);

  const handleAdd = async (e) => {
    e.preventDefault();
    await api.createApplication(form);
    setForm({ job_title: '', company: '', location: 'Remote', salary_range: '', status: 'Applied', notes: '' });
    setShowAdd(false);
    await onRefresh();
  };

  const handleStatusChange = async (id, status) => {
    await api.updateApplication(id, { status });
    await onRefresh();
  };

  const handleDelete = async (id) => {
    await api.deleteApplication(id);
    await onRefresh();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Application Tracker</h2>
          <p className="text-sm text-slate-400">Track your pipeline from Saved to Offer with match & ATS scores.</p>
        </div>
        <button
          onClick={() => setShowAdd(!showAdd)}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition cursor-pointer"
        >
          <Plus className="w-4 h-4" />
          Add Application
        </button>
      </div>

      {showAdd && (
        <form
          onSubmit={handleAdd}
          className="rounded-2xl bg-slate-900/90 border border-slate-800 p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3"
        >
          <input
            type="text"
            placeholder="Job Title *"
            required
            value={form.job_title}
            onChange={(e) => setForm({ ...form, job_title: e.target.value })}
            className="px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
          />
          <input
            type="text"
            placeholder="Company *"
            required
            value={form.company}
            onChange={(e) => setForm({ ...form, company: e.target.value })}
            className="px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
          />
          <input
            type="text"
            placeholder="Location"
            value={form.location}
            onChange={(e) => setForm({ ...form, location: e.target.value })}
            className="px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
          />
          <input
            type="text"
            placeholder="Salary Range"
            value={form.salary_range}
            onChange={(e) => setForm({ ...form, salary_range: e.target.value })}
            className="px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
          />
          <select
            value={form.status}
            onChange={(e) => setForm({ ...form, status: e.target.value })}
            className="px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
          >
            {STATUSES.filter((s) => s !== 'All').map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <div className="flex gap-2">
            <button
              type="submit"
              className="flex-1 px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-semibold cursor-pointer"
            >
              Save
            </button>
            <button
              type="button"
              onClick={() => setShowAdd(false)}
              className="px-4 py-2 rounded-xl bg-slate-800 text-slate-300 text-sm cursor-pointer"
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      <div className="flex flex-wrap gap-2">
        {STATUSES.map((st) => (
          <button
            key={st}
            onClick={() => setFilter(st)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold border transition cursor-pointer ${
              filter === st
                ? 'bg-indigo-600/25 border-indigo-500/50 text-indigo-200'
                : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'
            }`}
          >
            {st}
          </button>
        ))}
      </div>

      {filtered.length === 0 ? (
        <div className="rounded-2xl bg-slate-900/50 border border-slate-800 p-10 text-center text-slate-400 text-sm">
          No applications in this stage yet. Save jobs from AI Job Search or click <strong>Add Application</strong>.
        </div>
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900/70">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-950/70 text-xs uppercase text-slate-400 border-b border-slate-800">
              <tr>
                <th className="px-4 py-3">Role & Company</th>
                <th className="px-4 py-3">Location</th>
                <th className="px-4 py-3">Match</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {filtered.map((app) => (
                <tr key={app.id} className="hover:bg-slate-800/30">
                  <td className="px-4 py-3.5">
                    <div className="font-semibold text-white">{app.job_title}</div>
                    <div className="text-xs text-slate-400">
                      {app.company} {app.salary_range ? `• ${app.salary_range}` : ''}
                    </div>
                  </td>
                  <td className="px-4 py-3.5 text-slate-300 text-xs">{app.location || '—'}</td>
                  <td className="px-4 py-3.5">
                    {app.match_score ? (
                      <span className="px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-300 text-xs font-semibold">
                        {app.match_score}%
                      </span>
                    ) : (
                      <span className="text-xs text-slate-500">—</span>
                    )}
                  </td>
                  <td className="px-4 py-3.5">
                    <select
                      value={app.status}
                      onChange={(e) => handleStatusChange(app.id, e.target.value)}
                      className={`px-2.5 py-1 rounded-lg text-xs font-semibold border bg-slate-950 cursor-pointer ${
                        STATUS_BADGE[app.status] || STATUS_BADGE.Saved
                      }`}
                    >
                      {STATUSES.filter((s) => s !== 'All').map((s) => (
                        <option key={s} value={s} className="bg-slate-900 text-white">
                          {s}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-4 py-3.5 text-right">
                    <button
                      onClick={() => handleDelete(app.id)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 cursor-pointer"
                      title="Delete application"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
