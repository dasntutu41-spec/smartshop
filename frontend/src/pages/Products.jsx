import React, { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api } from '../api'
import { useCart } from '../cart'
import { ProductCard } from '../components/Layout'

export default function Products() {
  const { add } = useCart()
  const [params] = useSearchParams()
  const q = params.get('q') || ''
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState(['All'])
  const [category, setCategory] = useState('All')
  const [aiResults, setAiResults] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => { api.categories().then((c) => setCategories(['All', ...c])) }, [])

  useEffect(() => {
    let live = true
    setLoading(true)
    if (q) {
      api.search(q)
        .then((data) => { if (live) { setAiResults(data); setProducts(data.results) } })
        .catch(() => live && setError('AI search failed - is the Django server running?'))
        .finally(() => live && setLoading(false))
    } else {
      setAiResults(null)
      api.products(category)
        .then(setProducts)
        .catch(() => live && setError('Could not load products - is the Django server running?'))
        .finally(() => live && setLoading(false))
    }
    return () => { live = false }
  }, [q, category])

  return (
    <div className="container">
      <div className="section-title" style={{ marginTop: 0 }}>
        {q ? `AI Semantic Search: "${q}"` : 'All Products'}
        <span className="tag">{q ? 'TF-IDF + cosine similarity' : 'Django REST API'}</span>
      </div>
      {aiResults && (
        <div className="ai-box">
          <h4>⚡ AI Search Engine</h4>
          <div className="muted" style={{ marginBottom: 8 }}>
            {aiResults.results.length} result(s) ranked by semantic relevance in {aiResults.latency_ms} ms
            {aiResults.top && aiResults.top.name && <> · top match: <strong>{aiResults.top.name}</strong> (score {aiResults.top.score})</>}
          </div>
        </div>
      )}
      {!q && (
        <div style={{ display: 'flex', gap: 8, marginBottom: 18, flexWrap: 'wrap' }}>
          {categories.map((c) => (
            <button key={c}
              className={c === category ? 'btn' : 'btn secondary'}
              style={{ padding: '8px 16px', fontSize: 13.5 }}
              onClick={() => setCategory(c)}>{c}</button>
          ))}
        </div>
      )}
      {error && <div className="error-banner">{error}</div>}
      {loading ? <p className="muted">Loading…</p> : (
        products.length === 0
          ? <p className="muted">No products found{q ? ' for that query' : ''}. Try the AI chat assistant for help.</p>
          : <div className="grid">{products.map((p) => <ProductCard key={p.id} p={p} onAdd={add} showScore={!!q} />)}</div>
      )}
    </div>
  )
}
