import { Outlet, useLocation } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { TopBar } from './TopBar'
import { NotificationToastContainer } from '../notifications/NotificationToast'
import { useWebSocket } from '../../hooks/useWebSocket'

const PAGE_TITLES: Record<string, string> = {
  '/': 'Dashboard',
  '/screener': 'Screener',
  '/watchlist': 'Watchlist',
  '/alerts': 'Alertes',
  '/settings': 'Paramètres',
}

export function Layout() {
  useWebSocket()
  const { pathname } = useLocation()
  const title = PAGE_TITLES[pathname] || PAGE_TITLES[`/${pathname.split('/')[1]}`] || 'PEA-PME Scanner'

  return (
    <div className="flex h-screen bg-bone text-ink">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 overflow-auto">
        <TopBar title={title} />
        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
      <NotificationToastContainer />
    </div>
  )
}
