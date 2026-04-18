import { create } from 'zustand'
import type { Notification } from '../types/settings'

const MAX_NOTIFICATIONS = 5
const AUTO_DISMISS_MS = 8000

interface NotificationStore {
  notifications: Notification[]
  addNotification: (n: Omit<Notification, 'id' | 'timestamp'>) => void
  dismissNotification: (id: string) => void
  clearAll: () => void
}

export const useNotificationStore = create<NotificationStore>((set) => ({
  notifications: [],
  addNotification: (n) => {
    const notification: Notification = {
      ...n,
      id: crypto.randomUUID(),
      timestamp: Date.now(),
    }
    set((state) => ({
      notifications: [notification, ...state.notifications].slice(0, MAX_NOTIFICATIONS),
    }))
    setTimeout(() => {
      set((state) => ({
        notifications: state.notifications.filter(x => x.id !== notification.id),
      }))
    }, AUTO_DISMISS_MS)
  },
  dismissNotification: (id) =>
    set((state) => ({ notifications: state.notifications.filter(x => x.id !== id) })),
  clearAll: () => set({ notifications: [] }),
}))
