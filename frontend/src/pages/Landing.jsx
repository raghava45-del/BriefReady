import { Link } from 'react-router-dom'
import { ArrowRight, ClipboardPaste, FileDown, GitFork, MessageCircleQuestion, Quote, Radar, ScanSearch, Send } from 'lucide-react'
import { Badge, Logo } from '../ui.jsx'

const steps = [
  [ClipboardPaste, 'Paste the message', 'Drop in a chat, email or call note and give consent.'],
  [ScanSearch, 'See what is really there', 'Confirmed, unclear and missing points, each confirmed one backed by the client’s words.'],
  [Send, 'Ask, edit, export', 'Send prioritised questions, edit the brief and download a PDF.'],
]
const features = [
  [Quote, 'Evidence-based requirements', 'Click a requirement to highlight its exact words. No evidence, no “Confirmed”.'],
  [Radar, 'Project Risk Radar', 'Scope, timeline, budget, design, content and integration risks, with the reason each matters.'],
  [MessageCircleQuestion, 'Client question generator', 'P1 to P3 questions, ready to copy as a chat message or email.'],
  [GitFork, 'Scope boundary', 'Confirmed, unclear, missing and assumption, kept strictly apart.'],
  [FileDown, 'Adaptive brief builder', 'An editable brief and checklist, saved locally and exported to PDF.'],
]
const preview = [
  ['CONFIRMED', 'Website', '“website”'], ['CONFIRMED', 'Contact form', '“contact form”'],
  ['UNCLEAR', 'Visual style', '“modern”'], ['UNCLEAR', 'Timeline', '“quickly”'],
  ['MISSING', 'Number of pages', 'not stated'], ['MISSING', 'Deadline', 'not stated'],
]
const Mark = ({ children, warn }) => <mark className={`rounded px-1 ${warn ? 'bg-amber-200' : 'bg-teal-200'}`}>{children}</mark>

export default function Landing() {
  return (
    <div className="bg-white">
      <header className="sticky top-0 z-10 border-b border-slate-100 bg-white/85 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
          <Logo />
          <nav className="flex items-center gap-6 text-sm text-slate-600">
            <a href="#how" className="hidden hover:text-navy sm:block">How it works</a>
            <a href="#features" className="hidden hover:text-navy sm:block">Features</a>
            <a href="#preview" className="hidden hover:text-navy sm:block">Preview</a>
            <Link to="/app" className="btn-primary">Open app</Link>
          </nav>
        </div>
      </header>

      <section className="mx-auto max-w-3xl px-4 py-16 text-center md:py-24">
        <p className="mb-4 text-sm font-medium text-teal-700">For freelancers and small development teams</p>
        <h1 className="text-4xl font-semibold tracking-tight text-balance text-navy md:text-6xl">Turn vague client messages into clear project briefs.</h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600">Understand what your clients actually want. Identify missing requirements, uncover project risks and generate the right questions before development begins.</p>
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <Link to="/app/new" className="btn-primary !px-5 !py-3">Analyse a message <ArrowRight className="size-4" /></Link>
          <Link to="/app" className="btn-ghost !px-5 !py-3">View dashboard</Link>
        </div>
      </section>

      <section id="preview" className="scroll-mt-16 bg-navy px-4 py-16">
        <div className="mx-auto grid max-w-5xl gap-4 md:grid-cols-2">
          <div className="card p-6">
            <p className="text-xs font-medium tracking-wide text-slate-500 uppercase">Example client message</p>
            <p className="mt-4 text-xl leading-10">“Build a <Mark warn>modern</Mark> <Mark>website</Mark> <Mark warn>quickly</Mark> with a <Mark>contact form</Mark>.”</p>
          </div>
          <ul className="card divide-y divide-slate-100 px-5">
            {preview.map(([kind, name, evidence]) => (
              <li key={name} className="flex items-center gap-3 py-3 text-sm"><Badge tone={kind} /><span className="font-medium">{name}</span><span className="ml-auto text-slate-500">{evidence}</span></li>
            ))}
          </ul>
        </div>
      </section>

      <section id="how" className="mx-auto max-w-6xl scroll-mt-16 px-4 py-20">
        <h2 className="text-2xl font-semibold text-navy">How it works</h2>
        <ol className="mt-8 grid gap-4 md:grid-cols-3">
          {steps.map(([Icon, title, text], i) => (
            <li key={title} className="card p-6"><div className="flex items-center justify-between"><Icon className="size-6 text-teal-600" /><span className="text-sm text-slate-400">Step {i + 1}</span></div><h3 className="mt-4 font-semibold text-navy">{title}</h3><p className="mt-2 text-sm text-slate-600">{text}</p></li>
          ))}
        </ol>
      </section>

      <section id="features" className="scroll-mt-16 bg-slate-50 py-20">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="text-2xl font-semibold text-navy">Evidence first, assumptions never hidden</h2>
          <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {features.map(([Icon, title, text]) => (
              <div key={title} className="card p-6 transition hover:-translate-y-0.5 hover:shadow-md"><Icon className="size-6 text-teal-600" /><h3 className="mt-4 font-semibold text-navy">{title}</h3><p className="mt-2 text-sm text-slate-600">{text}</p></div>
            ))}
            <div className="flex flex-col justify-center rounded-xl bg-navy p-6 text-white"><h3 className="text-lg font-semibold">Start with one message.</h3><Link to="/app/new" className="btn-primary mt-4 self-start">New analysis <ArrowRight className="size-4" /></Link></div>
          </div>
        </div>
      </section>

      <footer className="border-t border-slate-200">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-8 text-sm text-slate-500">
          <Logo /><p>Code Syndicates · TryHackMe Hackathon, Round 2</p>
        </div>
      </footer>
    </div>
  )
}
