import { useState } from 'react'

export default function Flashcard({ card, stability = 0 }) {
  const [back, setBack] = useState(false)
  const m = card.mnemonic || card
  const d = card.drug
  const fadeName = stability > 5
  const fadeImg = stability > 15

  return (
    <div className="rise" style={{ perspective: '1400px' }}>
      <div className={'flip relative min-h-[320px] ' + (back ? 'back' : '')}
           onClick={() => setBack(!back)}>
        <div className="face glass glow rounded-3xl p-6 cursor-pointer">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold">{d.name}</h3>
            {m.verified === 1 && (
              <span className="text-xs px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-200 border border-emerald-400/30">
                Verified · {m.score?.toFixed(1)}/5
              </span>
            )}
          </div>
          <p className="mt-1 text-sm text-indigo-200/60">{d.klass} · {d.route}</p>

          <p className={'mt-5 text-lg leading-relaxed transition-opacity ' + (fadeImg ? 'opacity-30' : '')}>{m.body}</p>
          {m.story && <p className="mt-3 text-indigo-100/80 italic">{m.story}</p>}

          <div className="mt-6 grid grid-cols-3 gap-3 text-sm">
            <Cue label="Name" value={m.name_cue} dim={fadeName} />
            <Cue label="Class" value={m.klass_cue} />
            <Cue label="Mechanism" value={m.moa_cue} dim={fadeImg} />
          </div>
          <p className="mt-5 text-xs text-indigo-200/40">Tap card to flip for the drug facts</p>
        </div>

        <div className="face rear absolute inset-0 glass glow rounded-3xl p-6 cursor-pointer">
          <h3 className="text-lg font-semibold">{d.name} <span className="text-indigo-200/50 text-sm">{d.generic}</span></h3>
          <Row k="Class" v={d.klass} />
          <Row k="Mechanism" v={d.moa} />
          <Row k="Indication" v={d.indication} />
          <Row k="Adverse effects" v={d.adverse} />
          {d.schedule && <Row k="Schedule" v={d.schedule} />}
          <p className="mt-5 text-xs text-indigo-200/40">Tap to flip back</p>
        </div>
      </div>
    </div>
  )
}

function Cue({ label, value, dim }) {
  return (
    <div className={'rounded-2xl border border-indigo-300/15 bg-ink/50 p-3 transition-opacity ' + (dim ? 'opacity-30' : '')}>
      <div className="text-indigo-200/50 text-xs uppercase tracking-wide">{label}</div>
      <div className="font-semibold mt-1">{value}</div>
    </div>
  )
}

function Row({ k, v }) {
  return (
    <div className="mt-3">
      <div className="text-xs uppercase tracking-wide text-indigo-200/45">{k}</div>
      <div className="text-indigo-50/90">{v || '—'}</div>
    </div>
  )
}
