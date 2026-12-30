const API_BASE = import.meta.env.VITE_API_BASE || '';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      detail = err.detail || detail;
    } catch {}
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  getStats: () => request('/api/dashboard/stats'),
  listResumes: () => request('/api/resumes'),
  uploadResume: (file) => {
    const fd = new FormData();
    fd.append('file', file);
    return request('/api/resumes/upload', { method: 'POST', body: fd });
  },
  deleteResume: (id) => request(`/api/resumes/${id}`, { method: 'DELETE' }),
  searchJobs: (payload) =>
    request('/api/jobs/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  optimizeATS: (payload) =>
    request('/api/ats/optimize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  generateCoverLetter: (payload) =>
    request('/api/cover-letter/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  runFullPipeline: (payload) =>
    request('/api/agents/full-pipeline', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  listApplications: (status = 'All') =>
    request(`/api/applications${status && status !== 'All' ? `?status=${encodeURIComponent(status)}` : ''}`),
  createApplication: (payload) =>
    request('/api/applications', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  updateApplication: (id, payload) =>
    request(`/api/applications/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  deleteApplication: (id) => request(`/api/applications/${id}`, { method: 'DELETE' }),
  listAgentRuns: () => request('/api/agents/runs'),
};
