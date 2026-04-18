import { clsx } from 'clsx'

interface ScoreBarProps {
  label: string
  score: number | null | undefined
  color?: string
}

function barColor(score: number): string {
  if (score >= 75) return 'bg-brut-lime'
  if (score >= 60) return 'bg-brut-yellow'
  if (score >= 40) return 'bg-brut-orange'
  return 'bg-brut-red'
}

export function ScoreBar({ label, score, color }: ScoreBarProps) {
  const pct = score != null ? Math.min(100, Math.max(0, score)) : 0

  return (
    <div className="flex items-center gap-2">
      <span className="text-[10px] font-bold uppercase tracking-wider text-ink/70 w-10 shrink-0">{label}</span>
      <div className="flex-1 h-3 bg-white border-2 border-ink overflow-hidden">
        <div
          className={clsx('h-full transition-all duration-300', color || barColor(pct))}
          style={{ width: `${pct}%` }}
        />
      </div>
      <span className="text-xs font-mono font-bold text-ink w-8 text-right">
        {score != null ? score.toFixed(0) : '–'}
      </span>
    </div>
  )
}
