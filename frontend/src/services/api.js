// Resilient API Client connecting to FastAPI backend

const API_BASE = '/api';

async function request(endpoint, options = {}) {
  try {
    const res = await fetch(`${API_BASE}${endpoint}`, {
      headers: {
        'Content-Type': 'application/json',
        ...(options.headers || {}),
      },
      ...options,
    });

    if (!res.ok) {
      let detail = `Unable to complete request (${res.status})`;
      try {
        const errJson = await res.json();
        if (typeof errJson?.detail === 'string') {
          detail = errJson.detail;
          if (detail.includes('MongoDB') || detail.includes('database') || detail.includes('whitelist') || detail.includes('Atlas')) {
            detail = 'Service temporarily syncing. Please try again in a few moments.';
          }
        }
      } catch (e) {}
      const err = new Error(detail);
      err.status = res.status;
      throw err;
    }

    return await res.json();
  } catch (error) {
    console.error(`API [${endpoint}] failed:`, error.message);
    throw error;
  }
}

export const api = {
  getDays: () => request('/days'),
  updateDay: (dayNumber, data, options = {}) =>
    request(`/days/${dayNumber}`, { method: 'PUT', body: JSON.stringify(data), ...options }),

  getStats: () => request('/stats'),

  getWeightHistory: () => request('/weight-history'),
  logWeight: (weightKg, notes, date) =>
    request('/weight-log', { method: 'POST', body: JSON.stringify({ weight_kg: Number(weightKg), notes, date }) }),
  deleteWeightLog: (dayNumber) => request(`/weight-log/${dayNumber}`, { method: 'DELETE' }),

  getProfile: () => request('/profile'),
  updateProfile: (data) => request('/profile', { method: 'PUT', body: JSON.stringify(data) }),
};
