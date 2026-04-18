export interface Alert {
  id: number
  ticker: string | null
  alert_type: 'top20_entry' | 'score_change' | 'price_target' | 'daily_summary'
  threshold: number | null
  direction: 'above' | 'below' | null
  is_active: boolean
  created_at: string
}

export interface AlertHistory {
  id: number
  alert_id: number | null
  ticker: string | null
  alert_type: string
  triggered_at: string
  message: string | null
  sent_telegram: boolean
  sent_websocket: boolean
}

export interface WatchlistEntry {
  id: number
  ticker: string
  added_at: string
  price_alert_above: number | null
  price_alert_below: number | null
  notes: string | null
  name: string | null
  price: number | null
  total_score: number | null
  sector: string | null
}
