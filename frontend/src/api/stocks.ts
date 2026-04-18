import { useQuery } from '@tanstack/react-query'
import { apiClient } from './client'
import type { Stock, Snapshot } from '../types/stock'
import type { ScoreRecord } from '../types/score'

interface StocksParams {
  pea_pme_only?: boolean
  sector?: string
  market?: string
  min_score?: number
  max_score?: number
  min_market_cap?: number
  max_market_cap?: number
  sort_by?: string
  order?: string
  limit?: number
  offset?: number
}

export function useStocks(params: StocksParams = {}) {
  return useQuery<Stock[]>({
    queryKey: ['stocks', params],
    queryFn: () => apiClient.get('/api/v1/stocks', { params }).then(r => r.data),
    staleTime: 5 * 60 * 1000,
  })
}

export function useStock(ticker: string) {
  return useQuery<Stock>({
    queryKey: ['stock', ticker],
    queryFn: () => apiClient.get(`/api/v1/stocks/${ticker}`).then(r => r.data),
    enabled: !!ticker,
    staleTime: 5 * 60 * 1000,
  })
}

export function useStockHistory(ticker: string) {
  return useQuery<{ ticker: string; snapshots: Snapshot[]; scores: ScoreRecord[] }>({
    queryKey: ['stockHistory', ticker],
    queryFn: () => apiClient.get(`/api/v1/stocks/${ticker}/history`).then(r => r.data),
    enabled: !!ticker,
    staleTime: 5 * 60 * 1000,
  })
}
