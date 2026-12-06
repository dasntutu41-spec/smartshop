import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function Orders() {
  const [orders, setOrders] = useState([])
  const [error, setError] = useState('')
  useEffect(() => {
    api.orders().then(setOrders).catch(() => setError('Could not load orders - is the Django server running?'))
  }, [])
  return (
    <div className="container">
      <div className="section-title" style={{ marginTop: 0 }}>Recent Orders</div>
      {error && <div className="error-banner">{error}</div>}
      {orders.length === 0 && !error && <p className="muted">No orders yet. Place one from the catalogue!</p>}
      {orders.map((o) => (
        <div key={o.id} className="card" style={{ marginBottom: 12 }}>
          <div className="body">
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
              <strong>Order #{o.id} · {o.customer_name}</strong>
              <span className="score">{o.status}</span>
            </div>
            <div className="muted">{new Date(o.created_at).toLocaleString()} · {o.email}</div>
            {o.items.map((it) => (
              <div key={it.id} style={{ display: 'flex', justifyContent: 'space-between', marginTop: 8, fontSize: 14 }}>
                <span>{it.product_name} × {it.quantity}</span>
                <span>${Number(it.unit_price).toFixed(2)} each</span>
              </div>
            ))}
            <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 10, fontWeight: 800 }}>
              <span>Total</span><span>${Number(o.total).toFixed(2)}</span>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
