import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, ReferenceLine
} from 'recharts'
import type { ScoreRecord } from '../../types/score'

export function ScoreHistoryChart({ records }: { records: ScoreRecord[] }) {
  const data = [...records]
    .sort((a, b) => a.score_date.localeCompare(b.score_date))
    .map(r => ({
      date: r.score_date,
      total: r.total_score != null ? Math.round(r.total_score) : null,
      value: r.value_score != null ? Math.round(r.value_score) : null,
      quality: r.quality_score != null ? Math.round(r.quality_score) : null,
    }))

  if (!data.length) {
    return <div className="flex items-center justify-center h-40 text-gray-500 text-sm">Pas d'historique</div>
  }

  return (
    <ResponsiveContainer width="100%" height={200}>
      <LineChart data={data}>
        <CartesianGrid stroke="#1f2937" strokeDasharray="3 3" />
        <XAxis dataKey="date" tick={{ fill: '#6b7280', fontSize: 10 }} tickFormatter={d => d.slice(5)} />
        <YAxis domain={[0, 100]} tick={{ fill: '#6b7280', fontSize: 10 }} width={30} />
        <Tooltip
          contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }}
          labelStyle={{ color: '#9ca3af', fontSize: 11 }}
        />
        <ReferenceLine y={75} stroke="#22c55e" strokeDasharray="4 4" strokeOpacity={0.5} />
        <ReferenceLine y={60} stroke="#eab308" strokeDasharray="4 4" strokeOpacity={0.5} />
        <Line type="monotone" dataKey="total" stroke="#3b82f6" strokeWidth={2} dot={false} name="Total" />
        <Line type="monotone" dataKey="quality" stroke="#22c55e" strokeWidth={1.5} dot={false} name="Qualité" />
        <Line type="monotone" dataKey="value" stroke="#f59e0b" strokeWidth={1.5} dot={false} name="Valeur" />
      </LineChart>
    </ResponsiveContainer>
  )
}
