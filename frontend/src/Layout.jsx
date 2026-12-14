import { NavLink, Outlet } from 'react-router-dom'
import { FolderOpen, LayoutDashboard, Lock, PlusCircle } from 'lucide-react'
import { Logo } from './ui.jsx'

const links = [
  ['/app', 'Overview', LayoutDashboard],
  ['/app/new', 'New Analysis', PlusCircle],
  ['/app/projects', 'My Projects', FolderOpen],
]

export default function Layout() {
  return (
    <div className="min-h-screen md:flex">
      <aside className="bg-navy text-slate-300 md:sticky md:top-0 md:flex md:h-screen md:w-60 md:shrink-0 md:flex-col">
        <div className="p-4"><Logo light /></div>
        <nav className="flex gap-1 overflow-x-auto px-2 pb-2 md:flex-col">
          {links.map(([to, label, Icon]) => (
            <NavLink key={to} to={to} end className={({ isActive }) =>
              `flex items-center gap-2 rounded-lg px-3 py-2 text-sm whitespace-nowrap transition ${isActive ? 'bg-white/10 text-white' : 'hover:bg-white/5 hover:text-white'}`}>
              <Icon className="size-4" />{label}
            </NavLink>
          ))}
        </nav>
        <p className="mt-auto hidden gap-2 p-4 text-xs leading-relaxed text-slate-400 md:flex">
          <Lock className="size-4 shrink-0 text-teal-400" />Local rules-based analysis. No AI model or external service is used.
        </p>
      </aside>
      <main className="mx-auto w-full max-w-6xl min-w-0 p-4 md:p-8"><Outlet /></main>
    </div>
  )
}
