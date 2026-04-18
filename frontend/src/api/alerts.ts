import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from './client'
import type { Alert, AlertHistory } from '../types/alert'

export function useAlerts() {
  return useQuery<Alert[]>({
    queryKey: ['alerts'],
    queryFn: () => apiClient.get('/api/v1/alerts').then(r => r.data),
  })
}

export function useAlertHistory(ticker?: string, limit = 50) {
  return useQuery<AlertHistory[]>({
    queryKey: ['alertHistory', ticker, limit],
    queryFn: () => apiClient.get('/api/v1/alerts/history', { params: { ticker, limit } }).then(r => r.data),
    refetchInterval: 30 * 1000,
  })
}

export function useCreateAlert() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (body: Partial<Alert>) => apiClient.post('/api/v1/alerts', body).then(r => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['alerts'] }),
  })
}

export function useDeleteAlert() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => apiClient.delete(`/api/v1/alerts/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['alerts'] }),
  })
}
