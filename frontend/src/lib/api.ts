const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function fetchAPI(path: string, options?: RequestInit) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || 'API Error');
  }
  return res.json();
}

// ── Leads ──────────────────────────────────────────────
export const leadsAPI = {
  list: (params?: Record<string, string>) => {
    const qs = params ? '?' + new URLSearchParams(params).toString() : '';
    return fetchAPI(`/leads${qs}`);
  },
  get: (id: string) => fetchAPI(`/leads/${id}`),
  update: (id: string, data: Record<string, any>) =>
    fetchAPI(`/leads/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  archive: (id: string) => fetchAPI(`/leads/${id}/archive`, { method: 'POST' }),
  reEnrich: (id: string) => fetchAPI(`/leads/${id}/re-enrich`, { method: 'POST' }),
  stats: () => fetchAPI('/leads/stats/overview'),
};

// ── LinkedIn Queue ─────────────────────────────────────
export const queueAPI = {
  list: (status = 'queued') => fetchAPI(`/linkedin-queue?status=${status}`),
  markSent: (id: string) => fetchAPI(`/linkedin-queue/${id}/mark-sent`, { method: 'POST' }),
  markAccepted: (id: string) => fetchAPI(`/linkedin-queue/${id}/mark-accepted`, { method: 'POST' }),
  skip: (id: string) => fetchAPI(`/linkedin-queue/${id}/skip`, { method: 'POST' }),
  regenerate: (id: string) => fetchAPI(`/linkedin-queue/${id}/regenerate`, { method: 'POST' }),
};

// ── Replies ────────────────────────────────────────────
export const repliesAPI = {
  pending: () => fetchAPI('/replies/pending'),
  list: (params?: Record<string, string>) => {
    const qs = params ? '?' + new URLSearchParams(params).toString() : '';
    return fetchAPI(`/replies${qs}`);
  },
  approve: (id: string, reply?: string) =>
    fetchAPI(`/replies/${id}/approve`, {
      method: 'POST',
      body: JSON.stringify(reply ? { proposed_reply: reply } : {}),
    }),
  dismiss: (id: string) => fetchAPI(`/replies/${id}/dismiss`, { method: 'POST' }),
  edit: (id: string, data: Record<string, any>) =>
    fetchAPI(`/replies/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
};

// ── Reddit ─────────────────────────────────────────────
export const redditAPI = {
  signals: (params?: Record<string, string>) => {
    const qs = params ? '?' + new URLSearchParams(params).toString() : '';
    return fetchAPI(`/reddit/signals${qs}`);
  },
  actionSignal: (id: string) => fetchAPI(`/reddit/signals/${id}/action`, { method: 'POST' }),
  watchlist: () => fetchAPI('/reddit/watchlist'),
  addToWatchlist: (data: Record<string, any>) =>
    fetchAPI('/reddit/watchlist', { method: 'POST', body: JSON.stringify(data) }),
  removeFromWatchlist: (id: string) => fetchAPI(`/reddit/watchlist/${id}`, { method: 'DELETE' }),
};

// ── Campaigns ──────────────────────────────────────────
export const campaignsAPI = {
  list: () => fetchAPI('/campaigns'),
  get: (id: string) => fetchAPI(`/campaigns/${id}`),
  update: (id: string, data: Record<string, any>) =>
    fetchAPI(`/campaigns/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  killSwitch: (data: Record<string, any>) =>
    fetchAPI('/campaigns/kill-switch', { method: 'POST', body: JSON.stringify(data) }),
  killSwitchStatus: () => fetchAPI('/campaigns/kill-switch/status'),
};

// ── Metrics ────────────────────────────────────────────
export const metricsAPI = {
  weekly: () => fetchAPI('/metrics/weekly'),
  daily: () => fetchAPI('/metrics/daily'),
  sendHistory: (days = 30) => fetchAPI(`/metrics/send-history?days=${days}`),
};

// ── Imports ────────────────────────────────────────────
export const importsAPI = {
  apolloImport: (csvData: string) =>
    fetchAPI('/imports/apollo', { method: 'POST', body: JSON.stringify({ csv_data: csvData }) }),
  preview: (csvData: string) =>
    fetchAPI('/imports/preview', { method: 'POST', body: JSON.stringify({ csv_data: csvData }) }),
};
