import { useRef, useState } from 'react'
import { ShieldAlert, ShieldCheck } from 'lucide-react'
import { Badge } from '../ui.jsx'

const spans = (r) => [[r.start, r.end], [r.start2, r.end2]].filter(([a]) => a != null)

/** Server positions count code points, so split with Array.from (emoji-safe). */
function Message({ text, items, selected, onSelect, markRef }) {
  const chars = Array.from(text)
  const ranges = items.flatMap((r) => spans(r).map(([a, b]) => ({ a, b, r })))
  const cuts = [...new Set([0, chars.length, ...ranges.flatMap((x) => [x.a, x.b])])].sort((x, y) => x - y)
  return cuts.slice(0, -1).map((a, i) => {
    const part = chars.slice(a, cuts[i + 1]).join('')
    const covering = ranges.filter((x) => x.a <= a && x.b >= cuts[i + 1])
    if (!covering.length) return <span key={a}>{part}</span>
    const active = covering.some((x) => x.r.id === selected)
    return (
      <mark key={a} ref={active ? markRef : undefined} onClick={() => onSelect(covering[0].r.id)}
        className={`cursor-pointer rounded-sm transition ${active ? 'bg-teal-300 ring-2 ring-teal-500' : 'bg-teal-50 underline decoration-teal-400 decoration-dotted underline-offset-4'}`}>
        {part}
      </mark>
    )
  })
}

export default function Requirements({ project }) {
  const items = project.requirements.filter((r) => r.quote)
  const [selected, setSelected] = useState(null)
  const markRef = useRef(null)
  const select = (id) => {
    setSelected(id)
    requestAnimationFrame(() => markRef.current?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }))
  }
  return (
    <div className="grid items-start gap-4 lg:grid-cols-2">
      <section className="card p-5 lg:sticky lg:top-4 lg:order-2">
        <h2 className="text-sm font-semibold text-navy">Original message <span className="font-normal text-slate-500">(unchanged, {project.segments.length} segments)</span></h2>
        <p className="mt-3 max-h-[60vh] overflow-auto leading-8 break-words whitespace-pre-wrap">
          <Message text={project.message} items={items} selected={selected} onSelect={setSelected} markRef={markRef} />
        </p>
      </section>
      <ul className="space-y-3">
        {items.length === 0 && <li className="card p-5 text-sm text-slate-500">No requirement was recognised in this message. See Scope boundary for what is missing.</li>}
        {items.map((r) => (
          <li key={r.id}>
            <button onClick={() => select(r.id)} aria-pressed={selected === r.id}
              className={`card w-full p-4 text-left transition hover:border-teal-400 ${selected === r.id ? '!border-teal-500 ring-2 ring-teal-500/20' : ''}`}>
              <div className="flex items-start justify-between gap-2"><p className="font-medium text-navy">{r.text}</p><Badge tone={r.kind} /></div>
              <p className="mt-2 text-sm text-slate-600">Evidence: “{r.quote}”{r.quote2 && <> and “{r.quote2}”</>}</p>
              <p className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-500">
                <span>{r.code}</span><span>Segment {r.segment_label}</span>
                <span className={`flex items-center gap-1 ${r.verified ? 'text-teal-700' : 'text-rose-700'}`}>
                  {r.verified ? <ShieldCheck className="size-3.5" /> : <ShieldAlert className="size-3.5" />}{r.verified ? 'Quote verified' : 'Not verified'}
                </span>
                {r.occurrences > 1 && <span>phrase appears {r.occurrences}× in this segment</span>}
              </p>
              <p className="mt-1 text-xs text-slate-500">{r.note}</p>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
