import { useState } from 'react'
import { Badge, CopyButton } from '../ui.jsx'

function format(style, title, questions) {
  if (!questions.length) return ''
  const list = questions.map((q, i) => `${i + 1}. ${q.text}`)
  return style === 'chat'
    ? `Hi! A few quick questions before I start:\n\n${list.join('\n')}`
    : `Subject: Questions about ${title}\n\nHi,\n\nThank you for your message. Before I plan the work, could you please help me with the following?\n\n${list.join('\n')}\n\nBest regards`
}

export default function Questions({ project }) {
  const all = project.risks.map((r) => ({ ...r.question, resolved: r.resolved }))
    .sort((a, b) => a.priority.localeCompare(b.priority))
  const [picked, setPicked] = useState(() => new Set(all.filter((q) => !q.resolved && q.priority !== 'P3').map((q) => q.id)))
  const [style, setStyle] = useState('chat')
  const [draft, setDraft] = useState(null)
  const generated = format(style, project.title, all.filter((q) => picked.has(q.id)))
  const message = draft ?? generated
  const toggle = (id) => { const next = new Set(picked); next.has(id) ? next.delete(id) : next.add(id); setPicked(next); setDraft(null) }
  const labels = { P1: 'Critical', P2: 'Important', P3: 'Optional' }

  return (
    <div className="grid items-start gap-4 lg:grid-cols-2">
      <ul className="space-y-2">
        {all.length === 0 && <li className="card p-5 text-sm text-slate-500">No questions for this message.</li>}
        {all.map((q) => (
          <li key={q.id} className="card flex items-start gap-3 p-3">
            <input type="checkbox" className="mt-1 size-4 accent-teal-600" checked={picked.has(q.id)} onChange={() => toggle(q.id)} aria-label={`Include: ${q.text}`} />
            <div className="min-w-0 flex-1"><Badge tone={q.priority}>{q.priority} {labels[q.priority]}</Badge>{q.resolved && <span className="ml-2 text-xs text-teal-700">resolved</span>}<p className="mt-1 text-sm">{q.text}</p></div>
            <CopyButton text={q.text} label="" />
          </li>
        ))}
      </ul>
      <section className="card p-4 lg:sticky lg:top-4">
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="mr-auto font-semibold text-navy">Message to client</h2>
          {['chat', 'email'].map((s) => (
            <button key={s} onClick={() => { setStyle(s); setDraft(null) }} className={`${style === s ? 'btn-primary' : 'btn-ghost'} !py-1.5 capitalize`}>{s}</button>
          ))}
        </div>
        <textarea className="field mt-3 min-h-80" aria-label="Client message draft" value={message} onChange={(e) => setDraft(e.target.value)} placeholder="Select questions to build a message" />
        <div className="mt-2 flex items-center justify-between gap-2 text-xs text-slate-500">
          <span>{picked.size} selected. Nothing is sent automatically.</span>
          <CopyButton text={message} label="Copy message" className="btn-primary" />
        </div>
      </section>
    </div>
  )
}
