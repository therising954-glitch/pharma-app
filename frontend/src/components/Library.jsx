import { useEffect, useState } from 'react'
import { get, useDebounce } from '../api'

export default function Library() {
  const [q, setQ] = useState('')
  const [rows, setRows] = useState([])
  const [stats, setStats] = useState(null)
  const dq = useDebounce(q, 200)

  useEffect(() => {
    get('/api/drugs?q=' + encodeURIComponent(dq)).then(setRows).catch(() => setRows([]))
  }, [dq])

  useEffect(() => { get('/api/stats').then(setStats).catch(() => {}) }, [])

  return (
    <div className="space-y-5">
      {stats && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <Stat label="Drugs" value={stats.drugs} />
          <Stat label="Mnemonics" value={stats.mnemonics} />
          <Stat label="Cards" value={stats.cards} />
          <Stat label="Reviews" value={stats.reviews} />
        </div>
      )}
      <div className="glass glow rounded-2xl p-5">
        <input value={q} onChange={(e) => setQ(e.target.value)}
               placeholder="Browse the verified registry…"
               className="w-full bg-ink/60 border border-indigo-300/15 rounded-xl px-4 py-3 outline-none focus:border-accent" />
        <div className="mt-4 grid gap-3">
          {rows.map((d) => (
            <div key={d.id} className="rounded-xl border border-indigo-300/10 bg-ink/40 p-4">
              <div className="flex items-baseline justify-between">
                <h4 className="font-semibold">{d.name}</h4>
                <span className="text-xs text-indigo-200/45">{d.generic}</span>
              </div>
              <p className="text-sm text-accent/90 mt-0.5">{d.klass}</p>
              <p className="text-sm text-indigo-100/75 mt-2">{d.moa}</p>
              <p className="text-xs text-indigo-200/55 mt-2">Indication: {d.indication}</p>
              {d.adverse && <p className="text-xs text-rose-200/70 mt-1">Adverse: {d.adverse}</p>}
            </div>
          ))}
          {rows.length === 0 && <p className="text-sm text-indigo-200/50">No matches.</p>}
        </div>
      </div>
    </div>
  )
}

function Stat({ label, value }) {
  return (
    <div className="glass rounded-2xl p-4 text-center">
      <div className="text-2xl font-bold">{value}</div>
      <div className="text-xs uppercase tracking-wide text-indigo-200/50 mt-1">{label}</div>
    </div>
  )
}
