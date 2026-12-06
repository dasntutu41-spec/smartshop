import React, { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useCart } from '../cart'
import { ProductCard } from '../components/Layout'

export default function Home() {
  const { add } = useCart()
  const nav = useNavigate()
  const [q, setQ] = useState('')
  const [searching, setSearching] = useState(false)
  const [products, setProducts] = useState([])
  const [error, setError] = useState('')

  useEffect(() => { api.products().then(setProducts).catch(() => setError('Could not load products - is the Django server running?')) }, [])

  const doSearch = async (e) => {
    e.preventDefault()
    if (!q.trim()) return
    setSearching(true)
    nav(`/products?q=${encodeURIComponent(q)}`)
  }

  const bestsellers = [...products].sort((a, b) => b.sales - a.sales).slice(0, 4)

  return (
    <div className="container">
      <div className="hero">
        <h1>Shop smarter with AI</h1>
        <p>
          SmartShop AI is a next-generation e-commerce platform enhanced with five AI features:
          semantic smart search, personalized recommendations, a virtual shopping assistant,
          dynamic AI product descriptions and AI customer-review summarization.
        </p>
        <form className="ai-search" onSubmit={doSearch}>
          <input
            placeholder="Try natural language: 'gift for a runner under $60'"
            value={q}
            onChange={(e) => setQ(e.target.value)}
          />
          <button className="btn accent" disabled={searching}>{searching ? '…' : 'AI Search'}</button>
        </form>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="section-title">Best sellers <span className="tag">LIVE from Django API</span></div>
      <div className="grid">
        {bestsellers.map((p) => <ProductCard key={p.id} p={p} onAdd={add} />)}
      </div>

      <div className="section-title">Why SmartShop AI?</div>
      <div className="grid" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
        {[
          ['Semantic Smart Search', 'TF-IDF + cosine similarity understands what you mean, not just keywords.'],
          ['Personalized Recommendations', 'Content-based filtering learns from what you view.'],
          ['Virtual Shopping Assistant', 'A chatbot that finds products, answers policy questions and understands your budget.'],
        ].map(([t, d]) => (
          <div key={t} className="card"><div className="body">
            <h3 style={{ marginBottom: 8 }}>{t}</h3>
            <p className="muted">{d}</p>
          </div></div>
        ))}
      </div>
      <div className="footer">SmartShop AI - PDWD-GAS Summative Project · Django + React + MySQL</div>
    </div>
  )
}
