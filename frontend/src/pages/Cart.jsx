import React from 'react'
import { Link } from 'react-router-dom'
import { useCart } from '../cart'

export default function Cart() {
  const { items, update, total } = useCart()
  if (items.length === 0) {
    return (
      <div className="container">
        <div className="section-title" style={{ marginTop: 0 }}>Your Cart</div>
        <p className="muted" style={{ marginBottom: 18 }}>Your cart is empty.</p>
        <Link to="/products" className="btn">Browse products</Link>
      </div>
    )
  }
  return (
    <div className="container">
      <div className="section-title" style={{ marginTop: 0 }}>Your Cart</div>
      {items.map((i) => (
        <div key={i.id} className="cart-row">
          <img src={`/img/products/${i.image}`} alt={i.name} />
          <div style={{ flex: 1 }}>
            <Link to={`/products/${i.id}`}><strong>{i.name}</strong></Link>
            <div className="muted">${i.price.toFixed(2)} each</div>
          </div>
          <div className="qty">
            <button onClick={() => update(i.id, i.qty - 1)}>−</button>
            <span>{i.qty}</span>
            <button onClick={() => update(i.id, i.qty + 1)}>+</button>
          </div>
          <strong style={{ width: 90, textAlign: 'right' }}>${(i.price * i.qty).toFixed(2)}</strong>
        </div>
      ))}
      <div className="summary-card" style={{ maxWidth: 420, marginLeft: 'auto' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 15 }}>
          <span>Subtotal ({items.length} item{items.length > 1 ? 's' : ''})</span>
          <strong>${total.toFixed(2)}</strong>
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', margin: '6px 0 14px' }} className="muted">
          <span>Shipping</span><span>FREE</span>
        </div>
        <Link to="/checkout" className="btn accent" style={{ display: 'block', textAlign: 'center' }}>
          Proceed to checkout
        </Link>
      </div>
    </div>
  )
}
