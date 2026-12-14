import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Check, Copy, FileCheck2 } from 'lucide-react'

export function Logo({ light }) {
  return (
    <Link to="/" className={`flex items-center gap-2 text-lg font-semibold tracking-tight ${light ? 'text-white' : 'text-navy'}`}>
      <span className="grid size-8 place-items-center rounded-lg bg-navy ring-1 ring-white/10"><FileCheck2 className="size-5 text-teal-400" /></span>
      BriefReady
    </Link>
  )
}

const tones = {
  CONFIRMED: 'bg-teal-50 text-teal-800 ring-teal-600/20',
  UNCLEAR: 'bg-amber-50 text-amber-800 ring-amber-600/20',
  MISSING: 'bg-rose-50 text-rose-800 ring-rose-600/20',
  ASSUMPTION: 'bg-violet-50 text-violet-800 ring-violet-600/20',
  EXCLUDED: 'bg-slate-100 text-slate-700 ring-slate-500/20',
  High: 'bg-rose-50 text-rose-800 ring-rose-600/20',
  Medium: 'bg-amber-50 text-amber-800 ring-amber-600/20',
  Low: 'bg-slate-100 text-slate-700 ring-slate-500/20',
  P1: 'bg-navy text-white ring-navy',
  P2: 'bg-slate-200 text-slate-800 ring-slate-300',
  P3: 'bg-slate-100 text-slate-600 ring-slate-200',
}

export const Badge = ({ tone, children }) => (
  <span className={`inline-flex shrink-0 items-center rounded-md px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${tones[tone]}`}>
    {children ?? tone}
  </span>
)

export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text)
  } catch {
    const t = Object.assign(document.createElement('textarea'), { value: text })
    document.body.append(t); t.select(); document.execCommand('copy'); t.remove()
  }
}

export function CopyButton({ text, label = 'Copy', className = 'btn-ghost' }) {
  const [done, setDone] = useState(false)
  return (
    <button className={`${className} !px-3 !py-1.5`} onClick={async () => { await copyText(text); setDone(true); setTimeout(() => setDone(false), 1500) }}>
      {done ? <Check className="size-4" /> : <Copy className="size-4" />}{done ? 'Copied' : label}
    </button>
  )
}

export const ErrorBox = ({ message }) =>
  message ? <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">{message}</p> : null

export const date = (iso) => new Date(iso).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })
