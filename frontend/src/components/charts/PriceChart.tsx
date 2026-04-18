import { useState } from 'react'
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid
} from 'recharts'
import type { Snapshot } from '../../types/stock'
import { clsx } from 'clsx'

interface Props {
  snapshots: Snapshot[]
}

type Period = '1W' | '1M' | '3M' | '6M' | 'ALL'

const PERIODS: Period[] = ['1W', '1M', '3M', '6M', 'ALL']
const PERIOD_DAYS: Record<Period, number> = { '1W': 7, '1M': 30, '3M': 90, '6M': 180, ALL: 9999 }

export function PriceChart({ snapshots }: Props) {
  const [period, setPeriod] = useState<Period>('3M')
  const days = PERIOD_DAYS[period]
  const cutoff = new Date()
  cutoff.setDate(cutoff.getDate() - days)

  const filtered = snapshots
    .filter(s => new Date(s.snapshot_date) >= cutoff && s.price != null)
    .sort((a, b) => a.snapshot_date.localeCompare(b.snapshot_date))
    .map(s => ({ date: s.snapshot_date, price: s.price }))

  if (!filtered.length) {
    return <div className="flex items-center justify-center h-40 text-gray-500 text-sm">Pas de données de prix</div>
  }

  const prices = filtered.map(d => d.price as number)
  const minP = Math.min(...prices) * 0.98
  const maxP = Math.max(...prices) * 1.02

  return (
    <div>
      <div className="flex gap-1 mb-3">
        {PERIODS.map(p => (
          <button
            key={p}
            onClick={() => setPeriod(p)}
            className={clsx(
              'text-xs px-2.5 py-1 rounded font-medium transition-colors',
              period === p ? 'bg-blue-600 text-white' : 'bg-gray-800 text-gray-400 hover:text-gray-200'
            )}
          >
            {p}
          </button>
        ))}
      </div>
      <ResponsiveContainer width="100%" height={220}>
        <LineChart data={filtered}>
          <CartesianGrid stroke="#1f2937" strokeDasharray="3 3" />
          <XAxis
            dataKey="date"
            tick={{ fill: '#6b7280', fontSize: 10 }}
            tickFormatter={d => d.slice(5)}
          />
          <YAxis
            domain={[minP, maxP]}
            tick={{ fill: '#6b7280', fontSize: 10 }}
            tickFormatter={v => `${v.toFixed(1)}`}
            width={50}
          />
          <Tooltip
            contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }}
            labelStyle={{ color: '#9ca3af', fontSize: 11 }}
            formatter={(v) => [`${Number(v).toFixed(2)} €`, 'Prix']}
          />
          <Line
            type="monotone"
            dataKey="price"
            stroke="#3b82f6"
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 4, fill: '#3b82f6' }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
