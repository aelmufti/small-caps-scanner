import { useQuery } from '@tanstack/react-query'
import { apiClient } from './client'
import type { LeaderboardItem, ScoreRecord } from '../types/score'

export function useLeaderboard(limit = 20) {
  return useQuery<LeaderboardItem[]>({
    queryKey: ['leaderboard', limit],
    queryFn: () => apiClient.get('/api/v1/scores/leaderboard', { params: { limit } }).then(r => r.data),
    staleTime: 5 * 60 * 1000,
    refetchInterval: 10 * 60 * 1000, // re-fetch every 10 min
  })
}

export function useScoreHistory(ticker: string) {
  return useQuery<ScoreRecord[]>({
    queryKey: ['scoreHistory', ticker],
    queryFn: () => apiClient.get(`/api/v1/scores/history/${ticker}`).then(r => r.data),
    enabled: !!ticker,
  })
}
