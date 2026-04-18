import { useState, useMemo } from 'react'
import { Link } from 'react-router-dom'
import { ChevronUp, ChevronDown, Download, Star, Filter } from 'lucide-react'
import { useStocks } from '../api/stocks'
import { useAddToWatchlist } from '../api/watchlist'
import { ScoreBadge } from '../components/ui/ScoreBadge'
import { Spinner } from '../components/ui/Spinner'

type SortKey = 'latest_score' | 'market_cap' | 'name' | 'pe_ratio' | 'revenue_growth_yoy' | 'roe'

const MARKETS = ['Euronext Paris', 'Euronext Growth', 'Euronext Access']

function fmt(v: number | null | undefined, suffix = '') {
  return v != null ? `${v.toFixed(1)}${suffix}` : '—'
}

function fmtCap(v: number | null | undefined) {
  if (v == null) return '—'
  if (v >= 1e9) return `${(v / 1e9).toFixed(1)}B€`
  return `${(v / 1e6).toFixed(0)}M€`
}

export function Screener() {
  const [minScore, setMinScore] = useState(0)
  const [sectors, setSectors] = useState<string[]>([])
  const [markets, setMarkets] = useState<string[]>([])
  const [peaOnly, setPeaOnly] = useState(false)
  const [sortKey, setSortKey] = useState<SortKey>('latest_score')
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc')
  const [page, setPage] = useState(1)
  const [showFilters, setShowFilters] = useState(false)
  const PAGE_SIZE = 50

  const { data: stocks, isLoading } = useStocks({
    pea_pme_only: peaOnly || undefined,
    min_score: minScore > 0 ? minScore : undefined,
    limit: 500,
  })

  const addToWatchlist = useAddToWatchlist()

  const availableSectors = useMemo(() => {
    const s = new Set((stocks || []).map(x => x.sector).filter(Boolean) as string[])
    return Array.from(s).sort()
  }, [stocks])

  const filtered = useMemo(() => {
    let s = stocks || []
    if (sectors.length) s = s.filter(x => x.sector && sectors.includes(x.sector))
    if (markets.length) s = s.filter(x => x.market && markets.includes(x.market))
    s = [...s].sort((a, b) => {
      let av: number | string | null = null
      let bv: number | string | null = null
      if (sortKey === 'latest_score') { av = a.latest_score; bv = b.latest_score }
      else if (sortKey === 'market_cap') { av = a.market_cap; bv = b.market_cap }
      else if (sortKey === 'name') { av = a.name || ''; bv = b.name || '' }
      else if (sortKey === 'pe_ratio') { av = a.latest_snapshot?.pe_ratio ?? null; bv = b.latest_snapshot?.pe_ratio ?? null }
      else if (sortKey === 'revenue_growth_yoy') { av = a.latest_snapshot?.revenue_growth_yoy ?? null; bv = b.latest_snapshot?.revenue_growth_yoy ?? null }
      else if (sortKey === 'roe') { av = a.latest_snapshot?.roe ?? null; bv = b.latest_snapshot?.roe ?? null }
      if (av === null) return 1
      if (bv === null) return -1
      if (typeof av === 'string') return sortDir === 'asc' ? av.localeCompare(bv as string) : (bv as string).localeCompare(av)
      return sortDir === 'asc' ? (av as number) - (bv as number) : (bv as number) - (av as number)
    })
    return s
  }, [stocks, sectors, markets, sortKey, sortDir])

  const paginated = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)
  const totalPages = Math.ceil(filtered.length / PAGE_SIZE)

  function toggleSort(key: SortKey) {
    if (sortKey === key) setSortDir(d => d === 'asc' ? 'desc' : 'asc')
    else { setSortKey(key); setSortDir('desc') }
  }

  function SortIcon({ k }: { k: SortKey }) {
    if (sortKey !== k) return <ChevronDown className="h-3 w-3 opacity-30 inline ml-1" strokeWidth={3} />
    return sortDir === 'asc'
      ? <ChevronUp className="h-3 w-3 inline ml-1" strokeWidth={3} />
      : <ChevronDown className="h-3 w-3 inline ml-1" strokeWidth={3} />
  }

  function exportCSV() {
    const headers = ['Ticker', 'Nom', 'Score', 'Valeur', 'Croissance', 'Qualité', 'Momentum', 'Cap', 'P/E', 'ROE', 'Secteur', 'PEA-PME']
    const rows = filtered.map(s => [
      s.ticker, s.name || '', s.latest_score?.toFixed(1) || '',
      '', '', '', '',
      s.market_cap ? (s.market_cap / 1e6).toFixed(0) : '',
      s.latest_snapshot?.pe_ratio?.toFixed(1) || '',
      s.latest_snapshot?.roe != null ? (s.latest_snapshot.roe * 100).toFixed(1) : '',
      s.sector || '',
      s.pea_pme_eligible ? 'Oui' : 'Non',
    ])
    const csv = [headers, ...rows].map(r => r.join(',')).join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob)
    a.download = 'pea-pme-scanner.csv'; a.click()
  }

  const toggleMulti = (arr: string[], val: string, set: (a: string[]) => void) => {
    set(arr.includes(val) ? arr.filter(x => x !== val) : [...arr, val])
  }

  return (
    <div className="space-y-4">
      {/* Filter bar */}
      <div className="brut-card p-4">
        <div className="flex items-center justify-between mb-4 border-b-2 border-ink pb-2">
          <h2 className="text-sm font-black uppercase tracking-tight flex items-center gap-2">
            <Filter className="h-4 w-4" strokeWidth={3} />
            Filtres //
          </h2>
          <button onClick={() => setShowFilters(f => !f)} className="text-[11px] font-bold uppercase tracking-wider border-2 border-ink bg-brut-yellow px-2 py-1 hover:bg-brut-pink hover:text-white shadow-brut-sm">
            {showFilters ? '— Réduire' : '+ Tous filtres'}
          </button>
        </div>

        <div className="flex flex-wrap gap-4 items-end">
          {/* Score min */}
          <div>
            <label className="brut-label block mb-1.5">Score min: <span className="font-mono text-base">{minScore}</span></label>
            <input
              type="range" min={0} max={100} step={5} value={minScore}
              onChange={e => { setMinScore(+e.target.value); setPage(1) }}
              className="w-40 accent-ink"
            />
          </div>

          {/* PEA-PME */}
          <label className="flex items-center gap-2 cursor-pointer border-2 border-ink bg-white px-3 py-2 shadow-brut-sm hover:bg-brut-yellow">
            <input type="checkbox" checked={peaOnly} onChange={e => { setPeaOnly(e.target.checked); setPage(1) }}
              className="h-4 w-4 accent-ink" />
            <span className="text-xs font-bold uppercase tracking-wider">PEA-PME only</span>
          </label>

          {showFilters && (
            <>
              {/* Sectors */}
              <div>
                <p className="brut-label mb-1.5">Secteurs</p>
                <div className="flex flex-wrap gap-1">
                  {availableSectors.map(s => (
                    <button key={s} onClick={() => { toggleMulti(sectors, s, setSectors); setPage(1) }}
                      className={`text-[11px] font-bold uppercase tracking-wider px-2 py-1 border-2 border-ink transition-all ${sectors.includes(s) ? 'bg-brut-pink text-white shadow-brut-sm' : 'bg-white hover:bg-brut-yellow'}`}>
                      {s}
                    </button>
                  ))}
                </div>
              </div>

              {/* Markets */}
              <div>
                <p className="brut-label mb-1.5">Marchés</p>
                <div className="flex flex-wrap gap-1">
                  {MARKETS.map(m => (
                    <button key={m} onClick={() => { toggleMulti(markets, m, setMarkets); setPage(1) }}
                      className={`text-[11px] font-bold uppercase tracking-wider px-2 py-1 border-2 border-ink transition-all ${markets.includes(m) ? 'bg-brut-cyan text-ink shadow-brut-sm' : 'bg-white hover:bg-brut-yellow'}`}>
                      {m.replace('Euronext ', '')}
                    </button>
                  ))}
                </div>
              </div>
            </>
          )}

          <div className="ml-auto flex items-center gap-3">
            <span className="text-[11px] font-mono font-bold border-2 border-ink bg-bone px-2 py-1">
              {filtered.length} HITS
            </span>
            <button onClick={exportCSV} className="brut-btn bg-brut-lime text-xs">
              <Download className="h-3.5 w-3.5" strokeWidth={3} /> CSV
            </button>
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="brut-card overflow-hidden">
        {isLoading ? (
          <div className="flex justify-center py-16"><Spinner /></div>
        ) : !paginated.length ? (
          <div className="text-center py-16 font-bold uppercase text-ink/60">Aucun résultat</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-[10px] font-black uppercase tracking-widest border-b-4 border-ink bg-ink text-bone">
                  {[
                    { key: 'name' as SortKey, label: 'Société' },
                    { key: 'latest_score' as SortKey, label: 'Score' },
                    { key: 'market_cap' as SortKey, label: 'Cap.' },
                    { key: 'pe_ratio' as SortKey, label: 'P/E' },
                    { key: 'revenue_growth_yoy' as SortKey, label: 'Cro. CA' },
                    { key: 'roe' as SortKey, label: 'ROE' },
                  ].map(({ key, label }) => (
                    <th key={key} onClick={() => toggleSort(key)}
                      className="px-4 py-3 text-left cursor-pointer hover:bg-brut-pink select-none">
                      {label}<SortIcon k={key} />
                    </th>
                  ))}
                  <th className="px-4 py-3 text-left">Secteur</th>
                  <th className="px-4 py-3 text-left">Marché</th>
                  <th className="px-4 py-3 text-left">Élig.</th>
                  <th className="px-4 py-3" />
                </tr>
              </thead>
              <tbody>
                {paginated.map((s, i) => (
                  <tr key={s.ticker} className={`border-b-2 border-ink hover:bg-brut-yellow/30 transition-colors group ${i % 2 === 0 ? 'bg-white' : 'bg-bone'}`}>
                    <td className="px-4 py-3">
                      <Link to={`/stock/${s.ticker}`} className="font-black uppercase text-ink hover:bg-brut-pink hover:text-white px-1">
                        {s.ticker.replace('.PA', '')}
                      </Link>
                      <p className="text-[11px] font-mono text-ink/60 truncate max-w-[160px] mt-0.5">{s.name || '—'}</p>
                    </td>
                    <td className="px-4 py-3"><ScoreBadge score={s.latest_score} /></td>
                    <td className="px-4 py-3 font-mono font-bold">{fmtCap(s.market_cap)}</td>
                    <td className="px-4 py-3 font-mono font-bold">{fmt(s.latest_snapshot?.pe_ratio, 'x')}</td>
                    <td className="px-4 py-3 font-mono font-bold bg-brut-lime/30">
                      {s.latest_snapshot?.revenue_growth_yoy != null
                        ? `${(s.latest_snapshot.revenue_growth_yoy * 100).toFixed(1)}%` : '—'}
                    </td>
                    <td className="px-4 py-3 font-mono font-bold">
                      {s.latest_snapshot?.roe != null
                        ? `${(s.latest_snapshot.roe * 100).toFixed(1)}%` : '—'}
                    </td>
                    <td className="px-4 py-3 text-[11px] font-bold uppercase text-ink/70">{s.sector || '—'}</td>
                    <td className="px-4 py-3 text-[11px] font-bold uppercase text-ink/70">{s.market?.replace('Euronext ', '') || '—'}</td>
                    <td className="px-4 py-3">
                      {s.pea_pme_eligible && (
                        <span className="brut-tag bg-brut-cyan">✓</span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      <button
                        onClick={() => addToWatchlist.mutate({ ticker: s.ticker })}
                        className="opacity-0 group-hover:opacity-100 transition-opacity border-2 border-ink bg-white p-1 hover:bg-brut-yellow"
                      >
                        <Star className="h-4 w-4" strokeWidth={2.5} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-3">
          <button disabled={page === 1} onClick={() => setPage(p => p - 1)}
            className="brut-btn">←</button>
          <span className="text-sm font-mono font-bold border-2 border-ink bg-white px-3 py-2 shadow-brut-sm">
            Page {page} / {totalPages}
          </span>
          <button disabled={page === totalPages} onClick={() => setPage(p => p + 1)}
            className="brut-btn">→</button>
        </div>
      )}
    </div>
  )
}
