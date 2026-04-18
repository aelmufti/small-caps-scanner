import { useEffect, useRef, useCallback } from 'react'
import { WS_URL } from '../api/client'
import { useNotificationStore } from '../store/notifications'

const MAX_RETRIES = 5
const BASE_DELAY = 1000

export function useWebSocket() {
  const ws = useRef<WebSocket | null>(null)
  const retries = useRef(0)
  const pingInterval = useRef<ReturnType<typeof setInterval> | null>(null)
  const addNotification = useNotificationStore(s => s.addNotification)

  const connect = useCallback(() => {
    if (ws.current?.readyState === WebSocket.OPEN) return

    try {
      ws.current = new WebSocket(`${WS_URL}/ws`)

      ws.current.onopen = () => {
        retries.current = 0
        // Keepalive ping every 30s
        pingInterval.current = setInterval(() => {
          ws.current?.send('ping')
        }, 30000)
      }

      ws.current.onmessage = (evt) => {
        if (evt.data === 'pong') return
        try {
          const msg = JSON.parse(evt.data)
          addNotification({
            type: msg.type || 'info',
            title: msg.title || 'Notification',
            message: msg.message || '',
            ticker: msg.ticker,
            data: msg.data,
          })
        } catch {
          // ignore unparseable messages
        }
      }

      ws.current.onclose = () => {
        if (pingInterval.current) clearInterval(pingInterval.current)
        if (retries.current < MAX_RETRIES) {
          const delay = BASE_DELAY * Math.pow(2, retries.current)
          retries.current++
          setTimeout(connect, delay)
        }
      }

      ws.current.onerror = () => {
        ws.current?.close()
      }
    } catch {
      // WebSocket not available
    }
  }, [addNotification])

  useEffect(() => {
    connect()
    return () => {
      if (pingInterval.current) clearInterval(pingInterval.current)
      ws.current?.close()
    }
  }, [connect])
}
