import { clsx } from 'clsx'

interface ScoreBadgeProps {
  score: number | null | undefined
  size?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
}

function scoreColor(score: number): string {
  if (score >= 90) return 'bg-brut-lime text-ink'
  if (score >= 75) return 'bg-brut-cyan text-ink'
  if (score >= 60) return 'bg-brut-yellow text-ink'
  if (score >= 40) return 'bg-brut-orange text-ink'
  return 'bg-brut-red text-white'
}

function scoreLabel(score: number): string {
  if (score >= 90) return 'Excellent'
  if (score >= 75) return 'Bon'
  if (score >= 60) return 'Moyen'
  if (score >= 40) return 'Faible'
  return 'Médiocre'
}

export function ScoreBadge({ score, size = 'md', showLabel = false }: ScoreBadgeProps) {
  if (score == null) return <span className="text-ink/40 text-sm font-mono">N/A</span>

  const sizeClass = {
    sm: 'text-xs px-1.5 py-0.5 border-2 shadow-brut-sm',
    md: 'text-sm px-2 py-1 border-2 font-black shadow-brut-sm',
    lg: 'text-lg px-3 py-1.5 border-2 font-black shadow-brut',
  }[size]

  return (
    <span className={clsx('inline-flex items-center gap-1 font-mono border-ink', sizeClass, scoreColor(score))}>
      {score.toFixed(0)}
      {showLabel && <span className="text-[10px] font-bold uppercase tracking-wider opacity-80">/ {scoreLabel(score)}</span>}
    </span>
  )
}
