import React, { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import { api } from '../api'

export default function Admin() {
  const [user, setUser] = useState(null)
  const [creds, setCreds] = useState({ username: 'admin', password: '' })
  const [loginError, setLoginError] = useState('')
  const [kpis, setKpis] = useState(null)
  const [db, setDb] = useState(null)

  const load = () => {
    api.kpis().then(setKpis).catch(() => {})
    api.dbStatus().then(setDb).catch(() => {})
  }
  useEffect(() => {
    api.me().then((d) => { if (d.authenticated) { setUser(d.username); load() } })
  }, [])

  const doLogin = async (e) => {
    e.preventDefault()
    setLoginError('')
    try {
      await api.csrf()
      await api.login(creds.username, creds.password)
      setUser(creds.username)
      load()
    } catch {
      setLoginError('Invalid credentials. Try admin / admin123')
    }
  }

  if (!user) {
    return (
      <div className="login-box">
        <h2 style={{ marginBottom: 6 }}>Admin sign in</h2>
        <p className="muted" style={{ marginBottom: 18 }}>Staff access to the AI analytics dashboard.</p>
        {loginError && <div className="error-banner">{loginError}</div>}
        <form onSubmit={doLogin}>
          <div className="field">
            <label>Username</label>
            <input value={creds.username} onChange={(e) => setCreds({ ...creds, username: e.target.value })} />
          </div>
          <div className="field">
            <label>Password</label>
            <input type="password" value={creds.password} onChange={(e) => setCreds({ ...creds, password: e.target.value })} placeholder="admin123" />
          </div>
          <button className="btn" style={{ width: '100%' }}>Sign in</button>
        </form>
      </div>
    )
  }
  return <Dashboard kpis={kpis} db={db} />
}

function Dashboard({ kpis, db }) {
  const [gen, setGen] = useState({ name: '', category: 'Electronics', tags: '', price: '' })
  const [desc, setDesc] = useState('')
  const [busy, setBusy] = useState(false)

  if (!kpis) return <div className="container"><p className="muted">Loading dashboard…</p></div>

  const generate = async () => {
    if (!gen.name) return
    setBusy(true)
    try {
      const d = await api.describe(gen)
      setDesc(d.description)
    } finally { setBusy(false) }
  }

  return (
    <div className="container">
      <div className="section-title" style={{ marginTop: 0 }}>
        AI Analytics Dashboard
        <span className="tag">live Django + MySQL data</span>
        <span className="muted" style={{ marginLeft: 'auto' }}>
          Database: <span className="status-ok">{db ? `${db.vendor} (${db.database.split('.').pop()})` : '…'}</span>
        </span>
      </div>
      <div className="kpis">
        <div className="kpi"><div className="label">Total revenue</div><div className="value">${kpis.total_revenue.toLocaleString()}</div></div>
        <div className="kpi"><div className="label">Orders</div><div className="value">{kpis.total_orders}</div></div>
        <div className="kpi"><div className="label">Products</div><div className="value">{kpis.total_products}</div></div>
        <div className="kpi"><div className="label">Avg order value</div><div className="value">${kpis.avg_order_value.toFixed(2)}</div></div>
        <div className="kpi"><div className="label">Chat sessions</div><div className="value">{kpis.chat_sessions}</div></div>
      </div>

      <div className="section-title">Sales by category</div>
      <div className="card" style={{ padding: 20 }}>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={kpis.sales_by_category}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="category" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="sales" fill="#2563eb" radius={[6, 6, 0, 0]} name="Units sold" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24, marginTop: 26 }}>
        <div>
          <div className="section-title">Chatbot intents captured <span className="tag">NLP analytics</span></div>
          <table className="data">
            <thead><tr><th>Intent</th><th>Messages</th></tr></thead>
            <tbody>
              {kpis.chatbot_intents.map((r) => (
                <tr key={r.intent}><td>{r.intent}</td><td>{r.count}</td></tr>
              ))}
              {kpis.chatbot_intents.length === 0 && <tr><td colSpan={2} className="muted">No chats yet - open the assistant and say hello!</td></tr>}
            </tbody>
          </table>
          <div className="section-title">Top products</div>
          <table className="data">
            <thead><tr><th>Product</th><th>Units</th><th>Price</th></tr></thead>
            <tbody>
              {kpis.top_products.map((r) => (
                <tr key={r.id}><td>{r.name}</td><td>{r.sales}</td><td>${r.price.toFixed(2)}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <div>
          <div className="section-title">AI description generator <span className="tag">NLG</span></div>
          <div className="summary-card">
            <div className="field">
              <label>Product name</label>
              <input value={gen.name} onChange={(e) => setGen({ ...gen, name: e.target.value })} placeholder="e.g. Wireless Charging Pad" />
            </div>
            <div className="field">
              <label>Category</label>
              <select value={gen.category} onChange={(e) => setGen({ ...gen, category: e.target.value })}>
                {['Electronics', 'Fashion', 'Home', 'Fitness'].map((c) => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div className="field">
              <label>Tags / key features (comma separated)</label>
              <input value={gen.tags} onChange={(e) => setGen({ ...gen, tags: e.target.value })} placeholder="wireless charging, slim, LED indicator" />
            </div>
            <div className="field">
              <label>Price ($)</label>
              <input type="number" step="0.01" value={gen.price} onChange={(e) => setGen({ ...gen, price: e.target.value })} placeholder="39.99" />
            </div>
            <button className="btn accent" onClick={generate} disabled={busy || !gen.name}>
              {busy ? 'Generating…' : 'Generate with AI'}
            </button>
            {desc && (
              <div className="ai-box" style={{ marginTop: 14 }}>
                <h4>⚡ AI-generated copy - ready to paste into the catalogue</h4>
                <p style={{ fontSize: 13.5, lineHeight: 1.6 }}>{desc}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
