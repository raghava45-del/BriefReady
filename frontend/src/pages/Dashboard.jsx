import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { AlertTriangle, CheckCircle2, FileText, Plus, Trash2 } from 'lucide-react'
import { api } from '../api.js'
import { date, ErrorBox } from '../ui.jsx'

export default function Dashboard({ all }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const load = () => api.projects().then(setData).catch((e) => setError(e.message))
  useEffect(() => { load() }, [])

  const remove = async (p) => {
    if (!window.confirm(`Delete “${p.title}” and all of its data? This cannot be undone.`)) return
    try { await api.remove(p.id); await load() } catch (e) { setError(e.message) }
  }
  const stats = [['Total analyses', 'analyses', FileText], ['Confirmed requirements', 'confirmed', CheckCircle2], ['Open risks', 'open_risks', AlertTriangle]]
  const list = (data?.projects ?? []).filter((p) => p.title.toLowerCase().includes(query.toLowerCase()))
  const shown = all ? list : list.slice(0, 5)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold text-navy">{all ? 'My Projects' : 'Overview'}</h1>
        <Link to="/app/new" className="btn-primary"><Plus className="size-4" />New Analysis</Link>
      </div>
      <ErrorBox message={error} />
      {!all && (
        <div className="grid gap-4 sm:grid-cols-3">
          {stats.map(([label, key, Icon]) => (
            <div key={key} className="card p-5">
              <p className="flex items-center gap-2 text-sm text-slate-500"><Icon className="size-4 text-teal-600" />{label}</p>
              <p className="mt-2 text-3xl font-semibold text-navy">{data?.stats[key] ?? '–'}</p>
            </div>
          ))}
        </div>
      )}
      <section className="card">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-5 py-3">
          <h2 className="font-semibold text-navy">{all ? 'All projects' : 'Recent projects'}</h2>
          {all ? <input className="field !w-56" placeholder="Search projects" aria-label="Search projects" value={query} onChange={(e) => setQuery(e.target.value)} />
            : <Link to="/app/projects" className="text-sm text-teal-700 hover:underline">View all</Link>}
        </div>
        {shown.length === 0 ? (
          <p className="p-8 text-center text-sm text-slate-500">{data ? (query ? 'No project matches.' : 'No projects yet. Analyse your first client message.') : error ? '' : 'Loading…'}</p>
        ) : (
          <ul className="divide-y divide-slate-100">
            {shown.map((p) => (
              <li key={p.id} className="flex items-center gap-3 px-5 py-3 transition hover:bg-slate-50">
                <Link to={`/app/projects/${p.id}`} className="min-w-0 flex-1">
                  <p className="truncate font-medium text-navy">{p.title}</p>
                  <p className="text-xs text-slate-500">{p.source} · {date(p.created_at)} · {p.confirmed} confirmed · {p.open_risks} open risks{p.high_risks ? ` (${p.high_risks} high)` : ''}</p>
                </Link>
                <button onClick={() => remove(p)} aria-label={`Delete ${p.title}`} className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600"><Trash2 className="size-4" /></button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
