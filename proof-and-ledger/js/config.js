// Central configuration wired to the FastAPI backend (see README_API.md).
const ls = (k, d) => { try { return localStorage.getItem(k) ?? d } catch { return d } };
export const CONFIG = {
  API_BASE_URL: ls('pl.apiBase', 'https://proof-and-ledger-api.onrender.com'),
  USE_MOCK: ls('pl.mock', '0') === '1',
  ENDPOINTS: {
    health: '/health',
    requests: '/requests',
    request: '/requests/{id}',
    campaigns: '/campaigns',
    campaign: '/campaigns/{id}',
    evidence: '/cases/{id}/evidence',
    decide: '/cases/{id}/decide',
    validate: '/cases/{id}/plan/validate',
    media: '/media/{path}'
  }
};
