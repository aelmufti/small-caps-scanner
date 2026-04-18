import { Bell, RefreshCw } from 'lucide-react'
import { useNotificationStore } from '../../store/notifications'
import { useScanStatus } from '../../api/settings'

export function TopBar({ title }: { title: string }) {
  const notifications = useNotificationStore(s => s.notifications)
  const clearAll = useNotificationStore(s => s.clearAll)
  const { data: scanStatus } = useScanStatus()

  return (
    <header className="sticky top-0 z-10 bg-bone border-b-4 border-ink px-6 py-4 flex items-center justify-between">
      <h1 className="text-2xl font-black uppercase tracking-tight text-ink">
        ▸ {title}
      </h1>
      <div className="flex items-center gap-3">
        {scanStatus?.running && (
          <div className="flex items-center gap-2 border-2 border-ink bg-brut-cyan px-2.5 py-1 text-xs font-bold uppercase shadow-brut-sm">
            <RefreshCw className="h-3.5 w-3.5 animate-spin" strokeWidth={3} />
            <span>Scan en cours</span>
          </div>
        )}
        {scanStatus?.last_run && !scanStatus.running && (
          <span className="text-[11px] font-mono font-bold text-ink/70 uppercase">
            Last: {new Date(scanStatus.last_run + 'Z').toLocaleTimeString('fr-FR')}
          </span>
        )}
        {notifications.length > 0 && (
          <button
            onClick={clearAll}
            className="relative border-2 border-ink bg-white p-2 shadow-brut-sm transition-all hover:-translate-x-0.5 hover:-translate-y-0.5 hover:shadow-brut"
          >
            <Bell className="h-4 w-4 text-ink" strokeWidth={2.5} />
            <span className="absolute -top-2 -right-2 h-5 min-w-5 px-1 bg-brut-pink text-white text-[10px] font-black border-2 border-ink flex items-center justify-center">
              {notifications.length}
            </span>
          </button>
        )}
      </div>
    </header>
  )
}
