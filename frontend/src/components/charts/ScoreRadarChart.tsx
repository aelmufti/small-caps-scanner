import {
  Radar, RadarChart, PolarGrid, PolarAngleAxis, ResponsiveContainer, Tooltip
} from 'recharts'

interface Props {
  value_score: number | null
  growth_score: number | null
  quality_score: number | null
  momentum_score: number | null
}

export function ScoreRadarChart({ value_score, growth_score, quality_score, momentum_score }: Props) {
  const data = [
    { subject: 'Valeur', score: value_score ?? 0 },
    { subject: 'Croissance', score: growth_score ?? 0 },
    { subject: 'Qualité', score: quality_score ?? 0 },
    { subject: 'Momentum', score: momentum_score ?? 0 },
  ]

  return (
    <ResponsiveContainer width="100%" height={240}>
      <RadarChart data={data}>
        <PolarGrid stroke="#374151" />
        <PolarAngleAxis dataKey="subject" tick={{ fill: '#9ca3af', fontSize: 12 }} />
        <Radar
          name="Score"
          dataKey="score"
          stroke="#3b82f6"
          fill="#3b82f6"
          fillOpacity={0.25}
          strokeWidth={2}
        />
        <Tooltip
          contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }}
          labelStyle={{ color: '#f3f4f6' }}
          formatter={(v) => [`${Number(v).toFixed(0)}/100`, 'Score']}
        />
      </RadarChart>
    </ResponsiveContainer>
  )
}
