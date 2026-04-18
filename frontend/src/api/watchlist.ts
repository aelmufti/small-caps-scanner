import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from './client'
import type { WatchlistEntry } from '../types/alert'

export function useWatchlist() {
  return useQuery<WatchlistEntry[]>({
    queryKey: ['watchlist'],
    queryFn: () => apiClient.get('/api/v1/watchlist').then(r => r.data),
  })
}

export function useAddToWatchlist() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (body: { ticker: string; price_alert_above?: number; price_alert_below?: number; notes?: string }) =>
      apiClient.post('/api/v1/watchlist', body).then(r => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['watchlist'] }),
  })
}

export function useUpdateWatchlistEntry() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ ticker, ...body }: { ticker: string; price_alert_above?: number; price_alert_below?: number; notes?: string }) =>
      apiClient.patch(`/api/v1/watchlist/${ticker}`, body).then(r => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['watchlist'] }),
  })
}

export function useRemoveFromWatchlist() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (ticker: string) => apiClient.delete(`/api/v1/watchlist/${ticker}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['watchlist'] }),
  })
}
