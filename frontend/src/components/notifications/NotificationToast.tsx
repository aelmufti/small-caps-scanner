import { X, TrendingUp, Bell, Target, BarChart2 } from 'lucide-react'
import { useNotificationStore } from '../../store/notifications'
import type { Notification } from '../../types/settings'

function NotificationIcon({ type }: { type: string }) {
  switch (type) {
    case 'top20_entry':   return <TrendingUp className="h-4 w-4 text-ink" strokeWidth={3} />
    case 'score_change':  return <BarChart2 className="h-4 w-4 text-ink" strokeWidth={3} />
    case 'price_target':  return <Target className="h-4 w-4 text-ink" strokeWidth={3} />
    default:              return <Bell className="h-4 w-4 text-ink" strokeWidth={3} />
  }
}

function bgFor(type: string) {
  switch (type) {
    case 'top20_entry':  return 'bg-brut-lime'
    case 'score_change': return 'bg-brut-cyan'
    case 'price_target': return 'bg-brut-yellow'
    default:             return 'bg-white'
  }
}

function Toast({ n }: { n: Notification }) {
  const dismiss = useNotificationStore(s => s.dismissNotification)
  return (
    <div className="flex items-start gap-3 bg-white border-2 border-ink shadow-brut-lg w-80">
      <div className={`${bgFor(n.type)} border-r-2 border-ink p-3 self-stretch flex items-center`}>
        <NotificationIcon type={n.type} />
      </div>
      <div className="flex-1 min-w-0 py-2.5 pr-2">
        <p className="text-sm font-black uppercase tracking-tight text-ink">{n.title}</p>
        <p className="text-xs font-mono text-ink/80 mt-0.5 line-clamp-2">{n.message}</p>
      </div>
      <button
        onClick={() => dismiss(n.id)}
        className="border-l-2 border-ink p-2 self-stretch hover:bg-brut-pink hover:text-white transition-colors"
      >
        <X className="h-3.5 w-3.5" strokeWidth={3} />
      </button>
    </div>
  )
}

export function NotificationToastContainer() {
  const notifications = useNotificationStore(s => s.notifications)
  if (!notifications.length) return null

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-3">
      {notifications.map(n => <Toast key={n.id} n={n} />)}
    </div>
  )
}
