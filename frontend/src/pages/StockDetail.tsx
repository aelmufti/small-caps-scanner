import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Star, StarOff } from 'lucide-react'
import { useStock, useStockHistory } from '../api/stocks'
import { useAddToWatchlist, useRemoveFromWatchlist, useWatchlist } from '../api/watchlist'
import { ScoreBadge } from '../components/ui/ScoreBadge'
import { ScoreBar } from '../components/ui/ScoreBar'
import { Spinner } from '../components/ui/Spinner'
import { ScoreRadarChart } from '../components/charts/ScoreRadarChart'
import { PriceChart } from '../components/charts/PriceChart'
import { ScoreHistoryChart } from '../components/charts/ScoreHistoryChart'

function MetricRow({ label, value, suffix = '' }: { label: string; value: number | null | undefined; suffix?: string }) {
  return (
    <div className="flex justify-between items-center py-1.5 border-b border-dashed border-ink/30">
      <span className="text-xs font-bold uppercase tracking-wider text-ink/70">{label}</span>
      <span className="text-sm font-mono font-bold text-ink">
        {value != null ? `${value.toFixed(2)}${suffix}` : '—'}
      </span>
    </div>
  )
}

function SectionLabel({ children }: { children: React.ReactNode }) {
  return (
    <p className="text-[10px] font-black uppercase tracking-widest mt-3 mb-2 bg-ink text-bone px-2 py-1 inline-block">
      ▸ {children}
    </p>
  )
}

export function StockDetail() {
  const { ticker } = useParams<{ ticker: string }>()
  const { data: stock, isLoading } = useStock(ticker || '')
  const { data: history } = useStockHistory(ticker || '')
  const { data: watchlist } = useWatchlist()
  const addToWatchlist = useAddToWatchlist()
  const removeFromWatchlist = useRemoveFromWatchlist()

  const isInWatchlist = watchlist?.some(w => w.ticker === ticker)
  const snap = stock?.latest_snapshot

  if (isLoading) {
    return <div className="flex justify-center pt-20"><Spinner size="lg" /></div>
  }
  if (!stock) {
    return (
      <div className="text-center pt-20">
        <p className="font-bold uppercase mb-4">Action introuvable: {ticker}</p>
        <Link to="/screener" className="brut-btn bg-brut-yellow">← Retour au Screener</Link>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div className="brut-card p-5 bg-bone">
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-start gap-4">
            <Link to="/screener" className="border-2 border-ink bg-white p-2 shadow-brut-sm hover:bg-brut-yellow">
              <ArrowLeft className="h-5 w-5" strokeWidth={3} />
            </Link>
            <div>
              <div className="flex items-center gap-3 flex-wrap">
                <h1 className="text-3xl font-black uppercase tracking-tight">{ticker?.replace('.PA', '')}</h1>
                <ScoreBadge score={stock.latest_score} size="lg" showLabel />
                {stock.pea_pme_eligible && (
                  <span className="brut-tag bg-brut-cyan text-sm py-1 px-2">✓ PEA-PME</span>
                )}
              </div>
              <p className="font-mono text-sm text-ink/70 mt-2">
                {stock.name} <span className="text-ink/40">//</span> {stock.sector} <span className="text-ink/40">//</span> {stock.market}
              </p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            {snap?.price && (
              <div className="text-right border-2 border-ink bg-brut-yellow p-3 shadow-brut">
                <p className="text-3xl font-black font-mono leading-none">{snap.price.toFixed(2)}€</p>
                <p className="text-[10px] font-bold uppercase mt-1">Rang #{stock.latest_rank}</p>
              </div>
            )}
            <button
              onClick={() => isInWatchlist
                ? removeFromWatchlist.mutate(ticker!)
                : addToWatchlist.mutate({ ticker: ticker! })
              }
              className={`brut-btn ${isInWatchlist ? 'bg-brut-pink text-white' : 'bg-white'}`}
            >
              {isInWatchlist ? <StarOff className="h-4 w-4" strokeWidth={3} /> : <Star className="h-4 w-4" strokeWidth={3} />}
              {isInWatchlist ? 'Retirer' : 'Watch'}
            </button>
          </div>
        </div>
      </div>

      {/* Score breakdown + radar */}
      <div className="grid grid-cols-3 gap-4">
        <div className="col-span-1 brut-card p-4">
          <h3 className="text-sm font-black uppercase tracking-tight mb-4 border-b-2 border-ink pb-2">▸ Radar Facteurs</h3>
          <ScoreRadarChart
            value_score={stock.latest_score}
            growth_score={snap?.revenue_growth_yoy != null ? Math.min(100, snap.revenue_growth_yoy * 400 + 50) : null}
            quality_score={snap?.roe != null ? Math.min(100, snap.roe * 300 + 30) : null}
            momentum_score={snap?.price_3m_ago && snap?.price
              ? Math.min(100, ((snap.price - snap.price_3m_ago) / snap.price_3m_ago) * 200 + 50)
              : null}
          />
        </div>
        <div className="col-span-2 brut-card p-4">
          <h3 className="text-sm font-black uppercase tracking-tight mb-4 border-b-2 border-ink pb-2">▸ Score Composite</h3>
          <div className="space-y-4">
            <div className="flex items-center gap-4">
              <ScoreBadge score={stock.latest_score} size="lg" />
              <span className="text-lg font-black uppercase">// Score Total</span>
            </div>
            <div className="space-y-2 pt-2">
              <ScoreBar label="Val" score={null} color="bg-brut-cyan" />
              <ScoreBar label="Cro" score={null} color="bg-brut-lime" />
              <ScoreBar label="Qua" score={null} color="bg-brut-pink" />
              <ScoreBar label="Mom" score={null} color="bg-brut-yellow" />
            </div>
            <p className="text-[11px] font-mono font-bold border-t-2 border-dashed border-ink/30 pt-3">
              QUALITÉ 30% · VALEUR 25% · CROISSANCE 25% · MOMENTUM 20%
            </p>
          </div>
        </div>
      </div>

      {/* Price chart */}
      <div className="brut-card p-4">
        <h3 className="text-sm font-black uppercase tracking-tight mb-4 border-b-2 border-ink pb-2">▸ Évolution du Prix</h3>
        {history?.snapshots?.length ? (
          <PriceChart snapshots={history.snapshots} />
        ) : (
          <p className="text-ink/50 text-sm font-bold uppercase text-center py-8">Pas de données historiques</p>
        )}
      </div>

      {/* Fundamentals + score history */}
      <div className="grid grid-cols-2 gap-4">
        {/* Fundamentals */}
        <div className="brut-card p-4">
          <h3 className="text-sm font-black uppercase tracking-tight mb-3 border-b-2 border-ink pb-2">▸ Fondamentaux</h3>
          <div className="space-y-0">
            <SectionLabel>Valorisation</SectionLabel>
            <MetricRow label="P/E" value={snap?.pe_ratio} suffix="x" />
            <MetricRow label="P/B" value={snap?.pb_ratio} suffix="x" />
            <MetricRow label="EV/EBITDA" value={snap?.ev_ebitda} suffix="x" />
            <MetricRow label="P/FCF" value={snap?.price_to_fcf} suffix="x" />
            <SectionLabel>Croissance</SectionLabel>
            <MetricRow label="Croiss. CA" value={snap?.revenue_growth_yoy != null ? snap.revenue_growth_yoy * 100 : null} suffix="%" />
            <MetricRow label="Croiss. BPA" value={snap?.eps_growth_yoy != null ? snap.eps_growth_yoy * 100 : null} suffix="%" />
            <MetricRow label="Croiss. FCF" value={snap?.fcf_growth_yoy != null ? snap.fcf_growth_yoy * 100 : null} suffix="%" />
            <SectionLabel>Qualité</SectionLabel>
            <MetricRow label="ROE" value={snap?.roe != null ? snap.roe * 100 : null} suffix="%" />
            <MetricRow label="ROIC" value={snap?.roic != null ? snap.roic * 100 : null} suffix="%" />
            <MetricRow label="Dette/CP" value={snap?.debt_to_equity} suffix="x" />
            <MetricRow label="Couv. intérêts" value={snap?.interest_coverage} suffix="x" />
            <MetricRow label="Marge brute" value={snap?.gross_margin != null ? snap.gross_margin * 100 : null} suffix="%" />
          </div>
        </div>

        {/* Score history */}
        <div className="brut-card p-4">
          <h3 className="text-sm font-black uppercase tracking-tight mb-3 border-b-2 border-ink pb-2">▸ Historique Score</h3>
          {history?.scores?.length ? (
            <ScoreHistoryChart records={history.scores} />
          ) : (
            <p className="text-ink/50 text-sm font-bold uppercase text-center py-8">Pas d'historique</p>
          )}

          {/* Company info */}
          <div className="mt-4 border-t-2 border-ink pt-4">
            <SectionLabel>Infos Société</SectionLabel>
            <div className="grid grid-cols-2 gap-x-4 gap-y-1.5 text-xs mt-2">
              {[
                ['ISIN', stock.isin], ['Pays', stock.country], ['Devise', stock.currency],
                ['Employés', stock.employees?.toLocaleString('fr')],
                ['Capi.', stock.market_cap ? `${(stock.market_cap / 1e6).toFixed(0)}M€` : null],
              ].map(([k, v]) => v && (
                <div key={k as string} className="border-b border-dashed border-ink/30 py-1">
                  <span className="font-bold uppercase tracking-wider text-ink/60">{k}: </span>
                  <span className="font-mono font-bold">{v}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
