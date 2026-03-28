const API = '/api';

export async function fetchStats() {
  const res = await fetch(`${API}/stats`);
  return res.json();
}

export async function fetchNodes(params = {}) {
  const qs = new URLSearchParams();
  if (params.status) qs.set('status', params.status);
  if (params.kind) qs.set('kind', params.kind);
  if (params.q) qs.set('q', params.q);
  const res = await fetch(`${API}/nodes?${qs}`);
  return res.json();
}

export async function fetchNode(id) {
  const res = await fetch(`${API}/nodes/${id}`);
  return res.json();
}

export async function updateNode(id, data) {
  const res = await fetch(`${API}/nodes/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  return res.json();
}

export async function batchUpdateStatus(nodeIds, status) {
  const res = await fetch(`${API}/nodes/batch-status?status=${status}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(nodeIds),
  });
  return res.json();
}

export async function fetchMeta() {
  const res = await fetch(`${API}/meta`);
  return res.json();
}
