import { NavLink } from 'react-router-dom'
import { LayoutDashboard, Search, Star, Bell, Settings, TrendingUp } from 'lucide-react'
import { clsx } from 'clsx'
import { useNotificationStore } from '../../store/notifications'

const NAV_ITEMS = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/screener', icon: Search, label: 'Screener' },
  { to: '/watchlist', icon: Star, label: 'Watchlist' },
  { to: '/alerts', icon: Bell, label: 'Alertes' },
  { to: '/settings', icon: Settings, label: 'Paramètres' },
]

export function Sidebar() {
  const notifications = useNotificationStore(s => s.notifications)

  return (
    <aside className="w-60 shrink-0 h-screen sticky top-0 bg-ink text-bone border-r-4 border-ink flex flex-col">
      {/* Logo */}
      <div className="px-4 py-5 border-b-4 border-bone bg-brut-yellow text-ink">
        <div className="flex items-center gap-2">
          <div className="border-2 border-ink bg-white p-1.5 shadow-brut-sm">
            <TrendingUp className="h-5 w-5 text-ink" strokeWidth={3} />
          </div>
          <div>
            <p className="text-base font-black uppercase tracking-tight leading-none">PEA-PME</p>
            <p className="text-[10px] font-bold uppercase tracking-widest mt-0.5">Small Caps //</p>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 py-4 px-3 space-y-2">
        {NAV_ITEMS.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 text-sm font-bold uppercase tracking-wide border-2 transition-all',
                isActive
                  ? 'bg-brut-pink text-ink border-bone shadow-[3px_3px_0_0_#f4f1ea]'
                  : 'border-transparent text-bone hover:bg-bone hover:text-ink hover:border-bone hover:shadow-[3px_3px_0_0_#fde047]'
              )
            }
          >
            <Icon className="h-4 w-4 shrink-0" strokeWidth={2.5} />
            <span>{label}</span>
            {label === 'Alertes' && notifications.length > 0 && (
              <span className="ml-auto bg-brut-yellow text-ink text-[10px] font-black border-2 border-ink h-5 min-w-5 px-1 flex items-center justify-center">
                {notifications.length}
              </span>
            )}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-4 py-3 border-t-4 border-bone bg-bone text-ink">
        <p className="text-[10px] font-bold uppercase tracking-wider">Scan ▸ 17:35</p>
        <p className="text-[10px] font-mono opacity-70">EUROPE/PARIS</p>
      </div>
    </aside>
  )
}
