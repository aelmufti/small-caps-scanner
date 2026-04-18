import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from './client'
import type { AppSettings, ScanStatus } from '../types/settings'

export function useSettings() {
  return useQuery<AppSettings>({
    queryKey: ['settings'],
    queryFn: () => apiClient.get('/api/v1/settings').then(r => r.data),
  })
}

export function useSaveSettings() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (body: AppSettings) => apiClient.post('/api/v1/settings', body).then(r => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['settings'] }),
  })
}

export function useTestTelegram() {
  return useMutation({
    mutationFn: () => apiClient.post('/api/v1/settings/telegram/test').then(r => r.data),
  })
}

export function useScanStatus() {
  return useQuery<ScanStatus>({
    queryKey: ['scanStatus'],
    queryFn: () => apiClient.get('/api/v1/scanner/status').then(r => r.data),
    refetchInterval: 5000,
  })
}

export function useTriggerScan() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => apiClient.post('/api/v1/scanner/run').then(r => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['scanStatus'] })
      qc.invalidateQueries({ queryKey: ['leaderboard'] })
      qc.invalidateQueries({ queryKey: ['stocks'] })
    },
  })
}
