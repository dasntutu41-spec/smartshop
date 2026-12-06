import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useCart } from '../cart'

export default function Checkout() {
  const { items, total, clear } = useCart()
  const nav = useNavigate()
  const [form, setForm] = useState({ customer_name: '', email: '', address: '' })
  const [error, setError] = useState('')
  const [placed, setPlaced] = useState(null)
  const [busy, setBusy] = useState(false)

  if (placed) {
    return (
      <div className="container">
        <div className="success-banner">
          🎉 Order #{placed.id} confirmed! Total ${Number(placed.total).toFixed(2)}. Thank you, {placed.customer_name}!
        </div>
        <Link to="/orders" className="btn">View my orders</Link>
        <Link to="/products" className="btn secondary" style={{ marginLeft: 10 }}>Continue shopping</Link>
      </div>
    )
  }
  if (items.length === 0) {
    return (
      <div className="container">
        <p className="muted" style={{ marginBottom: 18 }}>Your cart is empty.</p>
        <Link to="/products" className="btn">Browse products</Link>
      </div>
    )
  }

  const submit = async (e) => {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      const order = await api.createOrder({
        ...form,
        items: items.map((i) => ({ product_id: i.id, quantity: i.qty })),
      })
      clear()
      setPlaced(order)
    } catch (err) {
      setError(err.message.includes('stock') ? err.message : 'Checkout failed - is the Django server running?')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="container">
      <div className="section-title" style={{ marginTop: 0 }}>Checkout</div>
      {error && <div className="error-banner">{error}</div>}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 380px', gap: 30 }}>
        <form className="summary-card" onSubmit={submit}>
          <div className="field">
            <label>Full name</label>
            <input required value={form.customer_name} onChange={(e) => setForm({ ...form, customer_name: e.target.value })} placeholder="Iskandar Bin Hussin" />
          </div>
          <div className="field">
            <label>Email</label>
            <input required type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="you@example.com" />
          </div>
          <div className="field">
            <label>Delivery address</label>
            <textarea required rows={3} value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} placeholder="Street, city, postal code" />
          </div>
          <div className="field">
            <label>Payment method</label>
            <select defaultValue="card">
              <option value="card">Credit / Debit card (Visa, Mastercard)</option>
              <option value="paypal">PayPal</option>
              <option value="applepay">Apple Pay</option>
            </select>
          </div>
          <button className="btn accent" disabled={busy} style={{ width: '100%' }}>
            {busy ? 'Placing order…' : `Place order - $${total.toFixed(2)}`}
          </button>
          <p className="muted" style={{ marginTop: 10 }}>Payments are processed over an encrypted connection (HTTPS/TLS).</p>
        </form>
        <div className="summary-card">
          <h3 style={{ marginBottom: 14 }}>Order summary</h3>
          {items.map((i) => (
            <div key={i.id} style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8, fontSize: 14 }}>
              <span>{i.name} × {i.qty}</span><span>${(i.price * i.qty).toFixed(2)}</span>
            </div>
          ))}
          <hr style={{ border: 'none', borderTop: '1px solid #e2e8f0', margin: '12px 0' }} />
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 17, fontWeight: 800 }}>
            <span>Total</span><span>${total.toFixed(2)}</span>
          </div>
        </div>
      </div>
    </div>
  )
}
