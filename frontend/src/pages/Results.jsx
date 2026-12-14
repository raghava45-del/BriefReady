import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Trash2 } from 'lucide-react'
import { api } from '../api.js'
import { date, ErrorBox } from '../ui.jsx'
import Requirements from '../results/Requirements.jsx'
import Scope from '../results/Scope.jsx'
import Risks from '../results/Risks.jsx'
import Questions from '../results/Questions.jsx'
import BriefEditor from '../results/BriefEditor.jsx'

const TABS = ['Requirements', 'Scope boundary', 'Risk Radar', 'Questions', 'Project brief']

export default function Results() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [project, setProject] = useState(null)
  const [brief, setBrief] = useState(null)
  const [dirty, setDirty] = useState(false)
  const [tab, setTab] = useState(TABS[0])
  const [error, setError] = useState('')

  useEffect(() => {
    setProject(null); setError(''); setDirty(false); setTab(TABS[0])
    Promise.all([api.project(id), api.brief(id)])
      .then(([p, b]) => { setProject(p); setBrief(b) })
      .catch((e) => setError(e.message))
  }, [id])

  useEffect(() => {
    if (!dirty) return
    const warn = (e) => e.preventDefault()
    window.addEventListener('beforeunload', warn)
    return () => window.removeEventListener('beforeunload', warn)
  }, [dirty])

  const run = async (action) => {
    setError('')
    try { await action() } catch (e) { setError(e.message) }
  }
  const actions = {
    resolve: (risk, resolved) => run(async () => {
      await api.resolveRisk(id, risk.id, resolved)
      setProject((p) => ({ ...p, risks: p.risks.map((r) => (r.id === risk.id ? { ...r, resolved } : r)) }))
    }),
    assume: (text) => run(async () => {
      setProject(await api.addAssumption(id, text))
      setBrief((b) => ({ ...b, assumptions: [...b.assumptions, text] }))
    }),
    unassume: (item) => run(async () => {
      setProject(await api.removeAssumption(id, item.id))
      setBrief((b) => {
        const i = b.assumptions.indexOf(item.text)
        return { ...b, assumptions: b.assumptions.filter((_, n) => n !== i) }
      })
    }),
  }
  const remove = () => {
    if (window.confirm('Delete this project and all of its data? This cannot be undone.'))
      run(async () => { await api.remove(id); navigate('/app/projects') })
  }

  if (!project || !brief) return error ? <ErrorBox message={error} /> : <p className="text-sm text-slate-500">Loading…</p>

  const count = (kind) => project.requirements.filter((r) => r.kind === kind).length
  return (
    <div className="space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h1 className="text-2xl font-semibold break-words text-navy">{project.title}</h1>
          <p className="text-sm text-slate-500">{project.source} · {date(project.created_at)} · Local rules-based analysis (not AI)</p>
        </div>
        <button className="btn-ghost" onClick={remove}><Trash2 className="size-4" />Delete</button>
      </div>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[['Confirmed', count('CONFIRMED')], ['Unclear', count('UNCLEAR')], ['Missing', count('MISSING')], ['Open risks', project.risks.filter((r) => !r.resolved).length]].map(([label, n]) => (
          <div key={label} className="card px-4 py-3"><p className="text-xs text-slate-500">{label}</p><p className="text-2xl font-semibold text-navy">{n}</p></div>
        ))}
      </div>
      <div role="tablist" className="flex gap-1 overflow-x-auto border-b border-slate-200">
        {TABS.map((t) => (
          <button key={t} role="tab" aria-selected={tab === t} onClick={() => setTab(t)}
            className={`-mb-px border-b-2 px-3 py-2 text-sm whitespace-nowrap transition ${tab === t ? 'border-teal-600 font-medium text-navy' : 'border-transparent text-slate-500 hover:text-navy'}`}>
            {t}{t === 'Project brief' && dirty ? ' •' : ''}
          </button>
        ))}
      </div>
      <ErrorBox message={error} />
      {tab === 'Requirements' && <Requirements project={project} />}
      {tab === 'Scope boundary' && <Scope project={project} actions={actions} />}
      {tab === 'Risk Radar' && <Risks project={project} actions={actions} />}
      {tab === 'Questions' && <Questions project={project} />}
      {tab === 'Project brief' && <BriefEditor id={id} brief={brief} setBrief={setBrief} dirty={dirty} setDirty={setDirty} />}
    </div>
  )
}
