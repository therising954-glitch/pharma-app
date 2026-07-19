import { useState } from 'react'
import Generate from './components/Generate'
import Review from './components/Review'
import Library from './components/Library'

const TABS = [['generate', 'Generate'], ['review', 'Review'], ['library', 'Library']]

export default function App() {
  const [tab, setTab] = useState('generate')
  const [bump, setBump] = useState(0)

  return (
    <div className="min-h-screen">
      <div className="pointer-events-none fixed inset-0 opacity-60"
           style={{ background: 'radial-gradient(800px 400px at 20% -5%, #3b2f7a55, transparent), radial-gradient(700px 400px at 90% 0%, #1e4d6b55, transparent)' }} />
      <header className="relative max-w-3xl mx-auto px-5 pt-10 pb-4">
        <div className="flex items-center gap-3">
          <div className="h-11 w-11 rounded-2xl grid place-items-center text-xl font-bold glass glow">Rx</div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">PharmaMnemonic</h1>
            <p className="text-sm text-indigo-200/70">Verified, spaced-repetition pharmacology memory aid</p>
          </div>
        </div>
        <nav className="mt-6 inline-flex gap-1 p-1 rounded-xl glass">
          {TABS.map(([k, label]) => (
            <button key={k} onClick={() => setTab(k)}
                    className={'px-4 py-2 rounded-lg text-sm font-medium transition ' +
                      (tab === k ? 'bg-accent text-white shadow' : 'text-indigo-200/70 hover:text-white')}>
              {label}
            </button>
          ))}
        </nav>
      </header>

      <main className="relative max-w-3xl mx-auto px-5 py-6">
        {tab === 'generate' && <Generate onDone={() => setBump(bump + 1)} />}
        {tab === 'review' && <Review bump={bump} />}
        {tab === 'library' && <Library />}
      </main>

      <footer className="relative max-w-3xl mx-auto px-5 py-10 text-center text-xs text-indigo-200/40">
        Remember-level study aid only. Not clinical advice. No patient data is stored.
      </footer>
    </div>
  )
}
