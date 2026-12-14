import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ScanSearch } from 'lucide-react'
import { api } from '../api.js'
import { ErrorBox } from '../ui.jsx'

const MAX = 5000
const examples = [
  ['Website', 'Build a modern website quickly with a contact form.'],
  ['Online shop', 'I need an online shop with 20 products and card payments.'],
  ['Conflicting email', "Hi, we need a landing page by Friday. We don't need a blog. Maybe a gallery later.\nNo rush, whenever you can."],
]

export default function NewAnalysis() {
  const [form, setForm] = useState({ title: '', message: '', source: 'Chat', consent: false })
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()
  const set = (patch) => setForm((f) => ({ ...f, ...patch }))
  const length = [...form.message].length
  const ready = form.title.trim() && form.message.trim() && length <= MAX && form.consent && !busy

  const submit = async (e) => {
    e.preventDefault()
    setBusy(true); setError('')
    try {
      const project = await api.analyze(form)
      navigate(`/app/projects/${project.id}`)
    } catch (err) {
      setError(err.message); setBusy(false)
    }
  }

  return (
    <form onSubmit={submit} className="mx-auto max-w-3xl space-y-4">
      <h1 className="text-2xl font-semibold text-navy">New Analysis</h1>
      <div className="card space-y-5 p-5">
        <label className="block text-sm font-medium">Project title
          <input className="field mt-1" maxLength={120} value={form.title} onChange={(e) => set({ title: e.target.value })} placeholder="e.g. Bakery website" />
        </label>
        <fieldset>
          <legend className="mb-1 text-sm font-medium">Source</legend>
          <div className="inline-flex rounded-lg bg-slate-100 p-1">
            {['Chat', 'Email', 'Other'].map((s) => (
              <label key={s} className={`cursor-pointer rounded-md px-4 py-1.5 text-sm has-focus-visible:outline-2 has-focus-visible:outline-teal-500 ${form.source === s ? 'bg-white font-medium shadow-sm' : 'text-slate-600'}`}>
                <input type="radio" className="sr-only" name="source" checked={form.source === s} onChange={() => set({ source: s })} />{s}
              </label>
            ))}
          </div>
        </fieldset>
        <div>
          <label className="block text-sm font-medium" htmlFor="message">Client message</label>
          <textarea id="message" className="field mt-1 min-h-52" value={form.message} onChange={(e) => set({ message: e.target.value })} placeholder="Paste the client's message exactly as they sent it" />
          <div className="mt-1 flex flex-wrap justify-between gap-2 text-xs text-slate-500">
            <span className="flex flex-wrap gap-2">Try an example:
              {examples.map(([name, text]) => (
                <button type="button" key={name} className="text-teal-700 hover:underline" onClick={() => set({ message: text, title: form.title || name })}>{name}</button>
              ))}
            </span>
            <span className={length > MAX ? 'font-medium text-rose-600' : ''}>{length} / {MAX}</span>
          </div>
        </div>
        <label className="flex gap-3 rounded-lg bg-slate-50 p-3 text-sm">
          <input type="checkbox" className="mt-0.5 size-4 accent-teal-600" checked={form.consent} onChange={(e) => set({ consent: e.target.checked })} />
          <span>I consent to BriefReady processing and storing this message in its local database until I delete the project. It is analysed by local rules and not sent to any AI service. I have removed passwords, payment details and other secrets.</span>
        </label>
        <ErrorBox message={error} />
        <button className="btn-primary w-full !py-3" disabled={!ready}><ScanSearch className="size-4" />{busy ? 'Analysing…' : 'Analyse'}</button>
      </div>
    </form>
  )
}
