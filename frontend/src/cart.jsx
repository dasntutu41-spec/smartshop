import React, { createContext, useContext, useEffect, useState } from 'react'

const CartCtx = createContext(null)
export const useCart = () => useContext(CartCtx)

export function CartProvider({ children }) {
  const [items, setItems] = useState(() => {
    try { return JSON.parse(localStorage.getItem('cart') || '[]') } catch { return [] }
  })
  useEffect(() => { localStorage.setItem('cart', JSON.stringify(items)) }, [items])

  const add = (product, qty = 1) => {
    setItems((prev) => {
      const found = prev.find((i) => i.id === product.id)
      if (found) return prev.map((i) => (i.id === product.id ? { ...i, qty: i.qty + qty } : i))
      return [...prev, { id: product.id, name: product.name, price: Number(product.price), image: product.image, qty }]
    })
  }
  const update = (id, qty) => setItems((prev) => (qty <= 0 ? prev.filter((i) => i.id !== id) : prev.map((i) => (i.id === id ? { ...i, qty } : i))))
  const clear = () => setItems([])
  const total = items.reduce((s, i) => s + i.price * i.qty, 0)
  const count = items.reduce((s, i) => s + i.qty, 0)
  return <CartCtx.Provider value={{ items, add, update, clear, total, count }}>{children}</CartCtx.Provider>
}

export function useTrackView() {
  const push = (id) => {
    const viewed = JSON.parse(sessionStorage.getItem('viewed') || '[]')
    const next = [id, ...viewed.filter((v) => v !== id)].slice(0, 5)
    sessionStorage.setItem('viewed', JSON.stringify(next))
  }
  return push
}
