import { useState } from 'react'
import { Badge } from '../ui.jsx'

const order = { High: 0, Medium: 1, Low: 2 }

export default function Risks({ project, actions }) {
  const [filter, setFilter] = useState('All')
  const open = project.risks.filter((r) => !r.resolved)
  const list = project.risks.filter((r) => filter === 'All' || r.severity === filter)
    .sort((a, b) => a.resolved - b.resolved || order[a.severity] - order[b.severity])
  const categories = [...new Set(open.map((r) => r.category))]
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2">
        {['All', 'High', 'Medium', 'Low'].map((s) => (
          <button key={s} onClick={() => setFilter(s)} className={filter === s ? 'btn-primary !py-1.5' : 'btn-ghost !py-1.5'}>
            {s} ({s === 'All' ? project.risks.length : project.risks.filter((r) => r.severity === s).length})
          </button>
        ))}
        <p className="text-xs text-slate-500 sm:ml-auto">{categories.length ? `Open areas: ${categories.join(', ')}` : 'No open risks'}</p>
      </div>
      <ul className="grid gap-3 md:grid-cols-2">
        {list.map((r) => (
          <li key={r.id} className={`card flex flex-col p-4 ${r.resolved ? 'opacity-55' : ''}`}>
            <div className="flex items-center gap-2"><Badge tone={r.severity} /><span className="text-xs text-slate-500">{r.category}</span></div>
            <h3 className="mt-2 font-medium text-navy">{r.title}</h3>
            <p className="mt-1 text-sm text-slate-600">{r.why}</p>
            <p className="mt-2 rounded-lg bg-slate-50 p-2 text-sm"><b className="font-medium">Ask:</b> {r.question.text}</p>
            <label className="mt-auto flex items-center gap-2 pt-3 text-xs text-slate-600">
              <input type="checkbox" className="accent-teal-600" checked={r.resolved} onChange={(e) => actions.resolve(r, e.target.checked)} />Resolved
            </label>
          </li>
        ))}
      </ul>
    </div>
  )
}
