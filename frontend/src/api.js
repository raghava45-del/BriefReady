async function request(path, method = 'GET', body) {
  let res
  try {
    res = await fetch(`/api${path}`, {
      method,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new Error('Cannot reach the BriefReady server. Is the backend running?')
  }
  if (res.status === 204) return null
  const data = await res.json().catch(() => null)
  if (!res.ok || !data) throw new Error(data?.detail || `Request failed (${res.status}). Is the backend running?`)
  return data
}

export const api = {
  analyze: (body) => request('/analyze', 'POST', body),
  projects: () => request('/projects'),
  project: (id) => request(`/projects/${id}`),
  remove: (id) => request(`/projects/${id}`, 'DELETE'),
  brief: (id) => request(`/projects/${id}/brief`),
  saveBrief: (id, body) => request(`/projects/${id}/brief`, 'PUT', body),
  resolveRisk: (id, riskId, resolved) => request(`/projects/${id}/risks/${riskId}`, 'PATCH', { resolved }),
  addAssumption: (id, text) => request(`/projects/${id}/assumptions`, 'POST', { text }),
  removeAssumption: (id, itemId) => request(`/projects/${id}/assumptions/${itemId}`, 'DELETE'),
}
