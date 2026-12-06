import React, { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'

const SUGGESTIONS = ['gifts under $50', 'warm clothes for winter', 'best sellers', 'something for running']

export default function Chatbot() {
  const [open, setOpen] = useState(false)
  const [msgs, setMsgs] = useState([{
    role: 'bot',
    text: "Hi! I'm SmartShop AI, your shopping assistant. Ask me to find products, compare prices, or answer questions about shipping and returns.",
  }])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const sessionId = useRef(Math.random().toString(36).slice(2))
  const endRef = useRef(null)

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [msgs, open])

  const send = async (text) => {
    const message = (text ?? input).trim()
    if (!message || busy) return
    setInput('')
    setMsgs((m) => [...m, { role: 'user', text: message }])
    setBusy(true)
    try {
      const data = await api.chat(message, sessionId.current)
      setMsgs((m) => [...m, { role: 'bot', text: data.reply, intent: data.intent, cards: data.product_cards }])
    } catch (e) {
      setMsgs((m) => [...m, { role: 'bot', text: 'Sorry, something went wrong. Please try again.' }])
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <button className="chat-fab" onClick={() => setOpen(!open)} title="SmartShop AI Assistant">
        {open ? '×' : '💬'}
      </button>
      {open && (
        <div className="chat-panel">
          <div className="chat-head">
            SmartShop AI Assistant
            <small>Virtual shopping assistant - powered by NLP (Django + React demo)</small>
          </div>
          <div className="chat-msgs">
            {msgs.map((m, i) => (
              <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: 6, alignItems: m.role === 'user' ? 'flex-end' : 'flex-start' }}>
                <div className={`msg ${m.role}`}>
                  {m.text}
                  {m.intent && <span className="intent-tag">AI intent: {m.intent}</span>}
                </div>
                {m.cards && m.cards.length > 0 && (
                  <div className="chat-cards">
                    {m.cards.map((c) => (
                      <Link key={c.id} to={`/products/${c.id}`} className="chat-card" onClick={() => setOpen(false)}>
                        <img src={`/img/products/${c.image}`} alt={c.name} />
                        <div className="cc-body">
                          <div style={{ fontWeight: 600, lineHeight: 1.25 }}>{c.name}</div>
                          <div className="price" style={{ fontSize: 13 }}>${Number(c.price).toFixed(2)}</div>
                        </div>
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {busy && <div className="msg bot">Thinking…</div>}
            <div ref={endRef} />
          </div>
          <div className="quick-row">
            {SUGGESTIONS.map((s) => (
              <button key={s} onClick={() => send(s)}>{s}</button>
            ))}
          </div>
          <div className="chat-input">
            <input
              value={input}
              placeholder="Ask me anything… e.g. 'find me a gift under $50'"
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && send()}
            />
            <button onClick={() => send()}>Send</button>
          </div>
        </div>
      )}
    </>
  )
}
