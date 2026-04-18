export interface AppSettings {
  telegram_bot_token: string
  telegram_chat_id: string
  notification_top20_entry: boolean
  notification_score_change: boolean
  notification_daily_summary: boolean
  daily_summary_hour: number
  daily_summary_minute: number
}

export interface Notification {
  id: string
  type: string
  title: string
  message: string
  ticker?: string
  data?: Record<string, unknown>
  timestamp: number
}

export interface ScanStatus {
  running: boolean
  last_run: string | null
  last_result: Record<string, string | number | boolean | null> | null
}
