import { useEffect, useRef, useState } from 'react'

const BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

async function call(path, opts) {
  const r = await fetch(BASE + path, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  })
  if (!r.ok) {
    const e = await r.json().catch(() => ({ detail: r.statusText }))
    throw new Error(e.detail || 'request failed')
  }
  return r.json()
}

export const get = (p) => call(p)
export const post = (p, body) => call(p, { method: 'POST', body: JSON.stringify(body) })

export function useDebounce(value, ms) {
  const [v, setV] = useState(value)
  const t = useRef()
  useEffect(() => {
    clearTimeout(t.current)
    t.current = setTimeout(() => setV(value), ms)
    return () => clearTimeout(t.current)
  }, [value, ms])
  return v
}
