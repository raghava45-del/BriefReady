import { useState } from 'react'
import { X } from 'lucide-react'
import { Badge } from '../ui.jsx'

const columns = [
  ['CONFIRMED', 'Supported by verified client evidence'],
  ['UNCLEAR', 'Stated, but ambiguous'],
  ['MISSING', 'Needed, but not provided'],
  ['ASSUMPTION', 'Your unapproved guesses'],
]

export default function Scope({ project, actions }) {
  const [text, setText] = useState('')
  const of = (kind) => project.requirements.filter((r) => r.kind === kind)
  const logged = new Set(of('ASSUMPTION').map((r) => r.text))
  const excluded = of('EXCLUDED')
  return (
    <div className="space-y-4">
      <div className="grid items-start gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {columns.map(([kind, hint]) => (
          <section key={kind} className="card p-4">
            <Badge tone={kind} /><p className="mt-1 text-xs text-slate-500">{hint}</p>
            <ul className="mt-3 space-y-2">
              {of(kind).map((r) => (
                <li key={r.id} className="rounded-lg bg-slate-50 p-3 text-sm">
                  <div className="flex justify-between gap-2"><span className="font-medium break-words">{r.text}</span>
                    {kind === 'ASSUMPTION' && <button aria-label="Remove assumption" onClick={() => actions.unassume(r)}><X className="size-4 text-slate-400 hover:text-rose-600" /></button>}
                  </div>
                  {r.quote && <p className="mt-1 text-xs text-slate-500">“{r.quote}”</p>}
                  {kind === 'MISSING' && r.suggestion && !logged.has(r.suggestion) && (
                    <button className="mt-2 text-left text-xs text-violet-700 hover:underline" onClick={() => actions.assume(r.suggestion)}>Log assumption: “{r.suggestion}”</button>
                  )}
                </li>
              ))}
              {of(kind).length === 0 && <li className="text-sm text-slate-400">None</li>}
            </ul>
            {kind === 'ASSUMPTION' && (
              <form className="mt-3 flex gap-2" onSubmit={(e) => { e.preventDefault(); if (text.trim()) { actions.assume(text.trim()); setText('') } }}>
                <input className="field" maxLength={500} value={text} onChange={(e) => setText(e.target.value)} placeholder="Add your own" aria-label="New assumption" />
                <button className="btn-ghost">Add</button>
              </form>
            )}
          </section>
        ))}
      </div>
      {excluded.length > 0 && (
        <section className="card p-4"><Badge tone="EXCLUDED">RULED OUT BY CLIENT</Badge>
          <ul className="mt-2 text-sm">{excluded.map((r) => <li key={r.id}>{r.text} <span className="text-slate-500">— “{r.quote}”</span></li>)}</ul>
        </section>
      )}
    </div>
  )
}
