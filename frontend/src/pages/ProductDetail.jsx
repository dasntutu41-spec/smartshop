import React, { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { useCart, useTrackView } from '../cart'
import { ProductCard } from '../components/Layout'

export default function ProductDetail() {
  const { id } = useParams()
  const { add } = useCart()
  const trackView = useTrackView()
  const [p, setP] = useState(null)
  const [summary, setSummary] = useState(null)
  const [reco, setReco] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    trackView(Number(id))
    setSummary(null)
    api.product(id).then(setP).catch(() => setError('Product not found or server offline.'))
    api.summarize(id).then(setSummary).catch(() => {})
    api.recommend([Number(id)]).then((d) => setReco(d.recommendations)).catch(() => {})
  }, [id])

  if (error) return <div className="container"><div className="error-banner">{error}</div></div>
  if (!p) return <div className="container"><p className="muted">Loading…</p></div>

  return (
    <div className="container">
      <div className="detail">
        <div>
          <img src={`/img/products/${p.image}`} alt={p.name} />
          {summary && (
            <div className="ai-box">
              <h4>📝 AI Review Summary <span className="pill">{summary.count} reviews analyzed</span></h4>
              <p style={{ fontSize: 13.5, lineHeight: 1.55, marginBottom: 10 }}>{summary.summary}</p>
              {(summary.pros.length > 0 || summary.cons.length > 0) && (
                <div className="chips">
                  {summary.pros.map((w) => <span key={w} className="chip pro">+ {w}</span>)}
                  {summary.cons.map((w) => <span key={w} className="chip con">− {w}</span>)}
                </div>
              )}
            </div>
          )}
        </div>
        <div>
          <span className="pill">{p.category}</span>
          <h1>{p.name}</h1>
          <div className="stars">★ {Number(p.rating).toFixed(1)} <span className="muted">({p.rating_count} ratings · {p.reviews.length} reviews)</span></div>
          <div className="big-price">${Number(p.price).toFixed(2)}</div>
          <p className="desc">{p.description}</p>
          <p className="muted" style={{ marginBottom: 16 }}>
            {p.stock > 0 ? <>✅ In stock ({p.stock} available)</> : <span style={{ color: '#b91c1c' }}>Out of stock</span>}
          </p>
          <button className="btn" onClick={() => add(p)} disabled={p.stock <= 0}>Add to cart</button>
          <Link to="/cart" className="btn accent" style={{ marginLeft: 10 }}>Go to cart</Link>
        </div>
      </div>

      <div className="section-title">Customer Reviews</div>
      {p.reviews.map((r) => (
        <div key={r.id} className="card" style={{ marginBottom: 10 }}>
          <div className="body">
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <strong style={{ fontSize: 14 }}>{r.customer_name}</strong>
              <span className="stars">{'★'.repeat(r.rating)}{'☆'.repeat(5 - r.rating)}</span>
            </div>
            <p className="muted" style={{ marginTop: 4 }}>{r.comment}</p>
          </div>
        </div>
      ))}

      {reco.length > 0 && (
        <>
          <div className="section-title">You may also like <span className="tag">AI recommendations</span></div>
          <div className="grid">
            {reco.map((r) => <ProductCard key={r.id} p={r} showScore />)}
          </div>
        </>
      )}
    </div>
  )
}
