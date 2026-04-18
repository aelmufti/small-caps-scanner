export interface Snapshot {
  ticker: string
  snapshot_date: string
  price: number | null
  price_3m_ago: number | null
  price_6m_ago: number | null
  pe_ratio: number | null
  pb_ratio: number | null
  ev_ebitda: number | null
  price_to_fcf: number | null
  revenue_growth_yoy: number | null
  eps_growth_yoy: number | null
  fcf_growth_yoy: number | null
  roe: number | null
  roic: number | null
  debt_to_equity: number | null
  interest_coverage: number | null
  gross_margin: number | null
  volume_avg_30d: number | null
}

export interface Stock {
  id: number
  ticker: string
  name: string | null
  isin: string | null
  sector: string | null
  industry: string | null
  country: string | null
  market: string | null
  currency: string
  market_cap: number | null
  employees: number | null
  pea_pme_eligible: boolean
  is_active: boolean
  last_updated: string | null
  created_at: string | null
  latest_snapshot: Snapshot | null
  latest_score: number | null
  latest_rank: number | null
  price_change_1d_pct: number | null
}
