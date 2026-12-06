import React from 'react'
import { Link, NavLink } from 'react-router-dom'
import { useCart } from '../cart'

export default function Navbar() {
  const { count } = useCart()
  return (
    <header className="navbar">
      <Link to="/" className="logo">Smart<span>Shop</span> AI</Link>
      <nav>
        <NavLink to="/" end>Home</NavLink>
        <NavLink to="/products">Products</NavLink>
        <NavLink to="/orders">Orders</NavLink>
        <NavLink to="/admin">Admin</NavLink>
      </nav>
      <div className="nav-right">
        <Link to="/cart">Cart <span className="badge">{count}</span></Link>
      </div>
    </header>
  )
}

export function ProductCard({ p, showScore = false, onAdd }) {
  return (
    <div className="card">
      <Link to={`/products/${p.id}`}>
        <img src={`/img/products/${p.image}`} alt={p.name} />
      </Link>
      <div className="body">
        <h3><Link to={`/products/${p.id}`}>{p.name}</Link></h3>
        <div className="meta">
          <span className="pill">{p.category}</span>
          <span className="stars">★ {Number(p.rating).toFixed(1)}</span>
        </div>
        <div className="meta" style={{ marginTop: 8 }}>
          <span className="price">${Number(p.price).toFixed(2)}</span>
          {showScore && p.ai_score > 0 && <span className="score" title="AI relevance score">AI {Math.round(p.ai_score)}%</span>}
          <button className="btn" style={{ padding: '7px 14px', fontSize: 13 }} onClick={() => onAdd?.(p)}>Add to cart</button>
        </div>
      </div>
    </div>
  )
}
