const API = '/api'

function csrfToken() {
  const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)
  return m ? decodeURIComponent(m[1]) : ''
}

async function request(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) }
  if (options.method && options.method !== 'GET') headers['X-CSRFToken'] = csrfToken()
  const res = await fetch(API + path, {
    credentials: 'include',
    headers,
    ...options,
    headers,
  })
  if (!res.ok) {
    const detail = await res.text().catch(() => '')
    throw new Error(`API ${res.status}: ${detail.slice(0, 200)}`)
  }
  return res.json()
}

export const api = {
  products: (category) => request(`/products/${category && category !== 'All' ? `?category=${encodeURIComponent(category)}` : ''}`),
  product: (id) => request(`/products/${id}/`),
  categories: () => request('/categories/'),
  search: (q) => request(`/ai/search/?q=${encodeURIComponent(q)}`),
  recommend: (viewed) => request(`/ai/recommend/?viewed=${viewed.join(',')}`),
  chat: (message, sessionId) => request('/ai/chat/', {
    method: 'POST',
    body: JSON.stringify({ message, session_id: sessionId }),
  }),
  describe: (payload) => request('/ai/describe/', { method: 'POST', body: JSON.stringify(payload) }),
  summarize: (id) => request(`/ai/reviews/${id}/summarize/`),
  csrf: () => request('/auth/csrf/'),
  login: (username, password) => fetch(API + '/auth/login/', {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-CSRFToken': csrfToken() },
    body: new URLSearchParams({ username, password }),
  }).then(async (res) => {
    const data = await res.json()
    if (!res.ok || !data.ok) throw new Error(data.error || 'login failed')
    return data
  }),
  me: () => request('/auth/me/'),
  createOrder: (payload) => request('/orders/create/', { method: 'POST', body: JSON.stringify(payload) }),
  orders: () => request('/orders/'),
  kpis: () => request('/admin/kpis/'),
  dbStatus: () => request('/admin/db-status/'),
}
