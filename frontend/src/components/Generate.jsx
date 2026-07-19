import { useEffect, useState } from 'react'
import { get, post, useDebounce } from '../api'
import Flashcard from './Flashcard'

const PROVIDERS = [['mock', 'Offline'], ['openai', 'GPT-4o'], ['anthropic', 'Claude 3.5']]

export default function Generate({ onDone }) {
  const [query, setQuery] = useState('')
  const [provider, setProvider] = useState('mock')
  const [hits, setHits] = useState([])
  const [picked, setPicked] = useState(null)
  const [card, setCard] = useState(null)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const debounced = useDebounce(query, 200)

  useEffect(() => {
    if (!debounced) { setHits([]); return }
    get('/api/drugs?q=' + encodeURIComponent(debounced)).then(setHits).catch(() => setHits([]))
  }, [debounced])

  async function make(name) {
    setBusy(true); setErr(''); setCard(null); setPicked(name)
    try {
      const m = await post('/api/generate', { name, provider })
      setCard(m)
      onDone()
    } catch (e) {
      setErr(e.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="space-y-5">
      <div className="glass glow rounded-2xl p-5 rise">
        <div className="flex flex-col sm:flex-row gap-3">
          <input value={query} onChange={(e) => setQuery(e.target.value)}
                 placeholder="Search a drug, e.g. metformin"
                 className="flex-1 bg-ink/60 border border-indigo-300/15 rounded-xl px-4 py-3 outline-none focus:border-accent" />
          <select value={provider} onChange={(e) => setProvider(e.target.value)}
                  className="bg-ink/60 border border-indigo-300/15 rounded-xl px-3 py-3">
            {PROVIDERS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
        </div>

        {hits.length > 0 && (
          <ul className="mt-4 divide-y divide-indigo-300/10 rounded-xl overflow-hidden border border-indigo-300/10">
            {hits.map((d) => (
              <li key={d.id}>
                <button onClick={() => make(d.name)} disabled={busy}
                        className="w-full text-left px-4 py-3 hover:bg-accent/15 flex items-center justify-between">
                  <span>
                    <span className="font-medium">{d.name}</span>
                    <span className="text-indigo-200/50 text-sm ml-2">{d.klass}</span>
                  </span>
                  <span className="text-xs text-indigo-200/40">{d.generic}</span>
                </button>
              </li>
            ))}
          </ul>
        )}
        {busy && <p className="mt-4 text-sm text-indigo-200/60">Generating for {picked}…</p>}
        {err && <p className="mt-4 text-sm text-rose-300">{err}</p>}
      </div>

      {card && <Flashcard card={card} />}
    </div>
  )
}
