import { useState } from 'react'
import { Download, Plus, Printer, Save, ShieldAlert, ShieldCheck, X } from 'lucide-react'
import { api, API_BASE_URL } from '../api.js'
import { ErrorBox } from '../ui.jsx'

const lists = [
  ['unclear', 'Unclear requirements'], ['missing', 'Missing information'], ['excluded', 'Ruled out by the client'],
  ['risks', 'Risks'], ['questions', 'Client questions'], ['assumptions', 'Assumptions (unapproved)'],
]

const Section = ({ title, onAdd, children }) => (
  <section className="card p-4">
    <div className="mb-2 flex items-center justify-between"><h2 className="font-semibold text-navy">{title}</h2>
      {onAdd && <button className="flex items-center gap-1 text-sm text-teal-700" onClick={onAdd}><Plus className="size-4" />Add</button>}
    </div>
    <div className="space-y-2">{children}</div>
  </section>
)

const Line = ({ value, onChange, onRemove, label }) => (
  <div className="flex items-start gap-2">
    <textarea className="field field-sizing-content min-h-9 resize-y" rows={1} maxLength={1000} aria-label={label} value={value} onChange={(e) => onChange(e.target.value)} />
    <button aria-label={`Remove ${label}`} className="p-2 text-slate-400 hover:text-rose-600" onClick={onRemove}><X className="size-4" /></button>
  </div>
)

export default function BriefEditor({ id, brief, setBrief, dirty, setDirty }) {
  const [busy, setBusy] = useState(false)
  const [status, setStatus] = useState('')
  const [error, setError] = useState('')
  const change = (key, value) => { setBrief((b) => ({ ...b, [key]: value })); setDirty(true); setStatus('') }
  const edit = (key, i, value) => change(key, brief[key].map((x, n) => (n === i ? value : x)))
  const drop = (key, i) => change(key, brief[key].filter((_, n) => n !== i))

  const save = async () => {
    setBusy(true); setError('')
    try {
      setBrief(await api.saveBrief(id, brief)); setDirty(false); setStatus('Saved'); return true
    } catch (e) { setError(e.message); return false } finally { setBusy(false) }
  }
  const exportPdf = async () => {
    if (dirty && !(await save())) return
    window.location.assign(`${API_BASE_URL}/api/projects/${id}/export`)
  }
  const printView = async () => {
    const tab = window.open('', '_blank') // open during the click so it is not blocked
    if (dirty && !(await save())) return tab?.close()
    if (tab) tab.location = `${API_BASE_URL}/api/projects/${id}/export?format=html`
  }

  return (
    <div className="space-y-3">
      <div className="sticky top-0 z-10 flex flex-wrap items-center gap-2 bg-slate-50 py-2">
        <button className="btn-primary" onClick={save} disabled={busy}><Save className="size-4" />Save brief</button>
        <button className="btn-ghost" onClick={exportPdf} disabled={busy}><Download className="size-4" />Export PDF</button>
        <button className="btn-ghost" onClick={printView} disabled={busy}><Printer className="size-4" />Print view</button>
        <span role="status" className="text-sm text-slate-500">{dirty ? 'Unsaved changes' : status}</span>
      </div>
      <ErrorBox message={error} />
      <Section title="Project overview">
        <textarea className="field field-sizing-content min-h-24" maxLength={4000} aria-label="Project overview" value={brief.overview} onChange={(e) => change('overview', e.target.value)} />
      </Section>
      <Section title="Confirmed requirements" onAdd={() => change('confirmed', [...brief.confirmed, { text: '', evidence: null, verified: false }])}>
        {brief.confirmed.map((c, i) => (
          <div key={i}>
            <Line label="confirmed requirement" value={c.text} onRemove={() => drop('confirmed', i)}
              onChange={(text) => edit('confirmed', i, { ...c, text, verified: false })} />
            <p className={`mt-1 flex items-center gap-1 text-xs ${c.verified ? 'text-teal-700' : 'text-amber-700'}`}>
              {c.verified ? <><ShieldCheck className="size-3.5" />Evidence: “{c.evidence}”</> : <><ShieldAlert className="size-3.5" />Edited or added by you, not evidence-verified</>}
            </p>
          </div>
        ))}
      </Section>
      {lists.map(([key, title]) => (
        <Section key={key} title={title} onAdd={() => change(key, [...brief[key], ''])}>
          {brief[key].map((v, i) => <Line key={i} label={title} value={v} onChange={(x) => edit(key, i, x)} onRemove={() => drop(key, i)} />)}
          {brief[key].length === 0 && <p className="text-sm text-slate-400">None</p>}
        </Section>
      ))}
      <Section title="Checklist" onAdd={() => change('checklist', [...brief.checklist, { text: '', done: false }])}>
        {brief.checklist.map((c, i) => (
          <div key={i} className="flex items-start gap-2">
            <input type="checkbox" className="mt-3 size-4 accent-teal-600" aria-label={`Done: ${c.text}`} checked={c.done} onChange={(e) => edit('checklist', i, { ...c, done: e.target.checked })} />
            <div className="flex-1"><Line label="checklist item" value={c.text} onChange={(text) => edit('checklist', i, { ...c, text })} onRemove={() => drop('checklist', i)} /></div>
          </div>
        ))}
      </Section>
    </div>
  )
}
