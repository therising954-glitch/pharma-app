import { useEffect, useState } from 'react'
import { get, post } from '../api'
import Flashcard from './Flashcard'

const RATINGS = [
  [1, 'Again', 'bg-rose-500'],
  [2, 'Hard', 'bg-amber-500'],
  [3, 'Good', 'bg-emerald-500'],
  [4, 'Easy', 'bg-sky-500'],
]

export default function Review({ bump }) {
  const [queue, setQueue] = useState([])
  const [i, setI] = useState(0)
  const [guess, setGuess] = useState('')
  const [shown, setShown] = useState(false)

  function load() {
    get('/api/cards/due').then((q) => { setQueue(q); setI(0); setGuess(''); setShown(false) })
  }

  useEffect(load, [bump])

  const card = queue[i]

  async function rate(r) {
    await post('/api/cards/' + card.id + '/rate', { rating: r })
    if (i + 1 < queue.length) { setI(i + 1); setGuess(''); setShown(false) }
    else load()
  }

  if (!card) {
    return (
      <div className="glass rounded-2xl p-10 text-center text-indigo-200/60 rise">
        Nothing due right now. Generate a few mnemonics to build your deck.
      </div>
    )
  }

  const right = guess.trim().toLowerCase() === card.drug.klass.toLowerCase()

  return (
    <div className="space-y-5">
      <div className="flex justify-between text-sm text-indigo-200/60">
        <span>Card {i + 1} of {queue.length}</span>
        <span>Stability {card.stability.toFixed(1)} · Reps {card.reps}</span>
      </div>

      <Flashcard card={card} stability={card.stability} />

      {!shown ? (
        <div className="glass rounded-2xl p-4 flex flex-col sm:flex-row gap-3">
          <input value={guess} onChange={(e) => setGuess(e.target.value)}
                 placeholder="Recall the drug class…"
                 className="flex-1 bg-ink/60 border border-indigo-300/15 rounded-xl px-4 py-3 outline-none focus:border-accent" />
          <button onClick={() => setShown(true)}
                  className="px-5 py-3 rounded-xl bg-accent text-white font-medium">Reveal</button>
        </div>
      ) : (
        <div className="glass rounded-2xl p-4 rise">
          <p className={right ? 'text-emerald-300' : 'text-rose-300'}>
            Class: <strong>{card.drug.klass}</strong>{guess && (right ? ' · correct' : ' · not quite')}
          </p>
          <div className="grid grid-cols-4 gap-2 mt-4">
            {RATINGS.map(([v, l, c]) => (
              <button key={v} onClick={() => rate(v)}
                      className={c + ' text-white rounded-xl py-2.5 text-sm font-medium hover:opacity-90'}>{l}</button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
