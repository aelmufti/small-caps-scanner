import { Link } from 'react-router-dom'
import { TrendingUp, BarChart2, Clock, Activity, Star } from 'lucide-react'
import { useLeaderboard } from '../api/scores'
import { useAlertHistory } from '../api/alerts'
import { useScanStatus } from '../api/settings'
import { ScoreBadge } from '../components/ui/ScoreBadge'
import { ScoreBar } from '../components/ui/ScoreBar'
import { Spinner } from '../components/ui/Spinner'
import { useAddToWatchlist } from '../api/watchlist'
import type { LeaderboardItem } from '../types/score'

const STAT_BG = ['bg-brut-yellow', 'bg-brut-pink', 'bg-brut-cyan', 'bg-brut-lime']

function StatCard({ icon: Icon, label, value, sub, idx }: { icon: any; label: string; value: string; sub?: string; idx: number }) {
  return (
    <div className={`${STAT_BG[idx % 4]} border-2 border-ink shadow-brut p-4`}>
      <div className="flex items-center gap-2 text-ink text-[11px] font-bold uppercase tracking-widest mb-2">
        <Icon className="h-4 w-4" strokeWidth={3} />
        {label}
      </div>
      <p className="text-3xl font-black font-mono text-ink leading-none">{value}</p>
      {sub && <p className="text-[11px] font-mono font-bold text-ink/70 mt-2 uppercase">{sub}</p>}
    </div>
  )
}

function LeaderboardRow({ item }: { item: LeaderboardItem }) {
  const addToWatchlist = useAddToWatchlist()

  const perf3m = item.revenue_growth_yoy != null
    ? `+${(item.revenue_growth_yoy * 100).toFixed(1)}%`
    : '—'

  return (
    <tr className="border-b-2 border-ink hover:bg-brut-yellow/30 transition-colors group">
      <td className="px-4 py-3 text-ink/60 text-sm font-mono font-bold">#{item.rank}</td>
      <td className="px-4 py-3">
        <Link to={`/stock/${item.ticker}`} className="font-black uppercase text-ink hover:bg-brut-pink hover:text-white px-1">
          {item.ticker.replace('.PA', '')}
        </Link>
        <p className="text-[11px] font-mono text-ink/60 truncate max-w-[140px] mt-0.5">{item.name || '—'}</p>
      </td>
      <td className="px-4 py-3">
        <ScoreBadge score={item.total_score} />
      </td>
      <td className="px-4 py-3 w-44">
        <div className="space-y-1">
          <ScoreBar label="Val" score={item.value_score} />
          <ScoreBar label="Cro" score={item.growth_score} />
          <ScoreBar label="Qua" score={item.quality_score} />
          <ScoreBar label="Mom" score={item.momentum_score} />
        </div>
      </td>
      <td className="px-4 py-3 text-sm font-mono font-bold">
        {item.market_cap
          ? item.market_cap >= 1e9
            ? `${(item.market_cap / 1e9).toFixed(1)}B€`
            : `${(item.market_cap / 1e6).toFixed(0)}M€`
          : '—'}
      </td>
      <td className="px-4 py-3 text-sm font-mono font-bold">
        {item.pe_ratio ? `${item.pe_ratio.toFixed(1)}x` : '—'}
      </td>
      <td className="px-4 py-3 text-sm font-mono font-bold text-ink bg-brut-lime/40">{perf3m}</td>
      <td className="px-4 py-3 text-[11px] font-bold uppercase text-ink/70">{item.sector || '—'}</td>
      <td className="px-4 py-3">
        {item.pea_pme_eligible && (
          <span className="brut-tag bg-brut-cyan">PEA-PME</span>
        )}
      </td>
      <td className="px-4 py-3">
        <button
          onClick={() => addToWatchlist.mutate({ ticker: item.ticker })}
          className="opacity-0 group-hover:opacity-100 transition-opacity border-2 border-ink bg-white p-1 hover:bg-brut-yellow"
          title="Ajouter à la watchlist"
        >
          <Star className="h-4 w-4 text-ink" strokeWidth={2.5} />
        </button>
      </td>
    </tr>
  )
}

function RecentAlerts() {
  const { data: history } = useAlertHistory(undefined, 8)
  if (!history?.length) return (
    <div className="text-center text-ink/50 text-xs font-bold uppercase py-8">Aucune alerte</div>
  )
  return (
    <div className="space-y-2">
      {history.map(h => (
        <div key={h.id} className="flex items-start gap-2 p-2 border-2 border-ink bg-bone hover:bg-brut-yellow/40">
          <div className={`w-3 h-3 mt-1 shrink-0 border-2 border-ink ${h.sent_telegram ? 'bg-brut-lime' : 'bg-white'}`} />
          <div className="min-w-0">
            <p className="text-xs font-mono text-ink line-clamp-2">{h.message}</p>
            <p className="text-[10px] font-bold uppercase text-ink/60 mt-0.5">
              {new Date(h.triggered_at).toLocaleString('fr-FR', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}
            </p>
          </div>
        </div>
      ))}
    </div>
  )
}

export function Dashboard() {
  const { data: leaderboard, isLoading } = useLeaderboard(20)
  const { data: scanStatus } = useScanStatus()

  const topScore = leaderboard?.[0]?.total_score
  const avgScore = leaderboard?.length
    ? leaderboard.reduce((s, i) => s + i.total_score, 0) / leaderboard.length
    : 0

  return (
    <div className="flex gap-6 min-h-full">
      {/* Main content */}
      <div className="flex-1 min-w-0 space-y-6">
        {/* Stat cards */}
        <div className="grid grid-cols-4 gap-4">
          <StatCard idx={0} icon={BarChart2} label="Scorées" value={String(leaderboard?.length ?? '—')} />
          <StatCard idx={1} icon={TrendingUp} label="Top score" value={topScore ? `${topScore.toFixed(0)}` : '—'} sub="/ 100" />
          <StatCard idx={2} icon={Activity} label="Avg Top 20" value={avgScore ? `${avgScore.toFixed(0)}` : '—'} sub="/ 100" />
          <StatCard
            idx={3}
            icon={Clock}
            label="Last scan"
            value={scanStatus?.last_run
              ? new Date(scanStatus.last_run + 'Z').toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })
              : '—'}
            sub={scanStatus?.running ? '⏳ En cours' : 'Next ▸ 17:35'}
          />
        </div>

        {/* Leaderboard */}
        <div className="brut-card">
          <div className="px-6 py-4 border-b-4 border-ink bg-ink text-bone flex items-center justify-between">
            <h2 className="font-black uppercase tracking-tight text-lg">▸ TOP 20 // PEA-PME</h2>
            <Link to="/screener" className="text-xs font-bold uppercase tracking-wider bg-brut-yellow text-ink border-2 border-bone px-2 py-1 hover:bg-brut-pink hover:text-white">
              Voir tout →
            </Link>
          </div>

          {isLoading ? (
            <div className="flex justify-center py-16"><Spinner /></div>
          ) : !leaderboard?.length ? (
            <div className="text-center text-ink/60 py-16">
              <p className="mb-2 font-bold uppercase">Aucune donnée disponible</p>
              <Link to="/settings" className="brut-btn bg-brut-yellow">Lancer un scan →</Link>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-[10px] font-black uppercase tracking-widest border-b-4 border-ink bg-bone text-ink">
                    <th className="px-4 py-3 text-left">#</th>
                    <th className="px-4 py-3 text-left">Ticker</th>
                    <th className="px-4 py-3 text-left">Score</th>
                    <th className="px-4 py-3 text-left w-44">Détail</th>
                    <th className="px-4 py-3 text-left">Cap.</th>
                    <th className="px-4 py-3 text-left">P/E</th>
                    <th className="px-4 py-3 text-left">Cro. CA</th>
                    <th className="px-4 py-3 text-left">Secteur</th>
                    <th className="px-4 py-3 text-left">Élig.</th>
                    <th className="px-4 py-3" />
                  </tr>
                </thead>
                <tbody>
                  {leaderboard.map(item => <LeaderboardRow key={item.ticker} item={item} />)}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Right sidebar */}
      <div className="w-72 shrink-0 space-y-4">
        <div className="brut-card p-4">
          <h3 className="text-sm font-black uppercase tracking-tight mb-3 flex items-center gap-2 border-b-2 border-ink pb-2">
            <Activity className="h-4 w-4" strokeWidth={3} />
            Alertes Récentes
          </h3>
          <RecentAlerts />
          <Link to="/alerts" className="block text-center text-[11px] font-bold uppercase tracking-wider text-ink mt-3 border-2 border-ink bg-brut-yellow py-1.5 hover:bg-brut-pink hover:text-white shadow-brut-sm">
            Voir toutes →
          </Link>
        </div>

        <div className="brut-card p-4">
          <h3 className="text-sm font-black uppercase tracking-tight mb-3 border-b-2 border-ink pb-2">▸ Marchés</h3>
          <div className="space-y-2 text-sm">
            {[
              { name: 'Euronext Paris', suffix: 'XPAR', bg: 'bg-brut-yellow' },
              { name: 'Euronext Growth', suffix: 'ALXP', bg: 'bg-brut-cyan' },
              { name: 'Euronext Access', suffix: 'XMLI', bg: 'bg-brut-lime' },
            ].map(m => (
              <div key={m.name} className={`flex justify-between items-center border-2 border-ink ${m.bg} px-2 py-1.5`}>
                <span className="text-[11px] font-bold uppercase">{m.name}</span>
                <span className="text-[11px] font-mono font-black">{m.suffix}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
