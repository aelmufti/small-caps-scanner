export interface ScoreRecord {
  ticker: string
  score_date: string
  total_score: number | null
  value_score: number | null
  growth_score: number | null
  quality_score: number | null
  momentum_score: number | null
  rank: number | null
  in_top20: boolean
}

export interface LeaderboardItem {
  rank: number
  ticker: string
  name: string | null
  sector: string | null
  market: string | null
  market_cap: number | null
  pea_pme_eligible: boolean
  total_score: number
  value_score: number | null
  growth_score: number | null
  quality_score: number | null
  momentum_score: number | null
  price: number | null
  pe_ratio: number | null
  revenue_growth_yoy: number | null
  roe: number | null
  score_date: string
}
