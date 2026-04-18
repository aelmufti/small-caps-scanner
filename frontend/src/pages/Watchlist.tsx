import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Star, Trash2, Plus } from 'lucide-react'
import { useWatchlist, useRemoveFromWatchlist, useUpdateWatchlistEntry, useAddToWatchlist } from '../api/watchlist'
import { ScoreBadge } from '../components/ui/ScoreBadge'
import { Spinner } from '../components/ui/Spinner'
import type { WatchlistEntry } from '../types/alert'

function WatchlistCard({ entry }: { entry: WatchlistEntry }) {
  const remove = useRemoveFromWatchlist()
  const update = useUpdateWatchlistEntry()
  const [editingAbove, setEditingAbove] = useState(false)
  const [editingBelow, setEditingBelow] = useState(false)
  const [above, setAbove] = useState(entry.price_alert_above?.toString() || '')
  const [below, setBelow] = useState(entry.price_alert_below?.toString() || '')

  function saveAlerts() {
    update.mutate({
      ticker: entry.ticker,
      price_alert_above: above ? parseFloat(above) : undefined,
      price_alert_below: below ? parseFloat(below) : undefined,
    })
    setEditingAbove(false)
    setEditingBelow(false)
  }

  return (
    <div className="brut-card p-4 transition-all hover:-translate-x-0.5 hover:-translate-y-0.5 hover:shadow-brut-lg">
      <div className="flex items-start justify-between mb-3">
        <div className="min-w-0">
          <Link to={`/stock/${entry.ticker}`} className="text-xl font-black uppercase text-ink hover:bg-brut-pink hover:text-white px-1 inline-block">
            {entry.ticker.replace('.PA', '')}
          </Link>
          <p className="text-[11px] font-mono text-ink/70 truncate max-w-[180px] mt-1">{entry.name || '—'}</p>
          <p className="text-[10px] font-bold uppercase text-ink/50 mt-0.5">{entry.sector || ''}</p>
        </div>
        <div className="flex items-center gap-2">
          <ScoreBadge score={entry.total_score} />
          <button onClick={() => remove.mutate(entry.ticker)} className="border-2 border-ink bg-white p-1.5 hover:bg-brut-red hover:text-white transition-colors shadow-brut-sm">
            <Trash2 className="h-3.5 w-3.5" strokeWidth={3} />
          </button>
        </div>
      </div>

      {/* Price */}
      {entry.price && (
        <div className="bg-brut-yellow border-2 border-ink px-3 py-2 mb-3 shadow-brut-sm">
          <p className="text-2xl font-black font-mono text-ink leading-none">{entry.price.toFixed(2)}€</p>
        </div>
      )}

      {/* Price alerts */}
      <div className="space-y-2 border-t-2 border-ink pt-3">
        <p className="brut-label">▸ Alertes Prix</p>
        <div className="flex items-center gap-2">
          <span className="text-[10px] font-black uppercase tracking-wider text-ink bg-brut-lime border-2 border-ink px-1.5 py-0.5 w-20">↑ Above</span>
          {editingAbove ? (
            <input
              type="number" value={above} onChange={e => setAbove(e.target.value)}
              onBlur={saveAlerts} onKeyDown={e => e.key === 'Enter' && saveAlerts()}
              autoFocus
              className="brut-input flex-1 text-xs py-1 px-2"
              placeholder="€"
            />
          ) : (
            <button onClick={() => setEditingAbove(true)}
              className="text-xs font-mono font-bold border-2 border-ink bg-white px-2 py-1 hover:bg-brut-yellow flex-1 text-left">
              {above ? `${above}€` : '+ Fixer'}
            </button>
          )}
        </div>
        <div className="flex items-center gap-2">
          <span className="text-[10px] font-black uppercase tracking-wider text-white bg-brut-red border-2 border-ink px-1.5 py-0.5 w-20">↓ Below</span>
          {editingBelow ? (
            <input
              type="number" value={below} onChange={e => setBelow(e.target.value)}
              onBlur={saveAlerts} onKeyDown={e => e.key === 'Enter' && saveAlerts()}
              autoFocus
              className="brut-input flex-1 text-xs py-1 px-2"
              placeholder="€"
            />
          ) : (
            <button onClick={() => setEditingBelow(true)}
              className="text-xs font-mono font-bold border-2 border-ink bg-white px-2 py-1 hover:bg-brut-yellow flex-1 text-left">
              {below ? `${below}€` : '+ Fixer'}
            </button>
          )}
        </div>
      </div>

      <p className="text-[10px] font-mono font-bold text-ink/50 uppercase mt-3 border-t border-dashed border-ink/30 pt-2">
        Added {new Date(entry.added_at).toLocaleDateString('fr-FR')}
      </p>
    </div>
  )
}

export function Watchlist() {
  const { data: watchlist, isLoading } = useWatchlist()
  const [newTicker, setNewTicker] = useState('')
  const add = useAddToWatchlist()

  function handleAdd() {
    if (!newTicker.trim()) return
    const ticker = newTicker.toUpperCase().includes('.') ? newTicker.toUpperCase() : `${newTicker.toUpperCase()}.PA`
    add.mutate({ ticker })
    setNewTicker('')
  }

  return (
    <div className="space-y-6">
      {/* Add ticker */}
      <div className="brut-card p-4 flex items-center gap-3">
        <div className="border-2 border-ink bg-brut-yellow p-2 shadow-brut-sm">
          <Star className="h-5 w-5 text-ink shrink-0" strokeWidth={3} />
        </div>
        <input
          type="text" value={newTicker} onChange={e => setNewTicker(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleAdd()}
          placeholder="ADD TICKER (ex: DLTA, DLTA.PA) ▸"
          className="brut-input flex-1 uppercase font-bold"
        />
        <button onClick={handleAdd} disabled={!newTicker.trim()} className="brut-btn bg-brut-pink text-white">
          <Plus className="h-4 w-4" strokeWidth={3} /> Ajouter
        </button>
      </div>

      {isLoading ? (
        <div className="flex justify-center pt-16"><Spinner /></div>
      ) : !watchlist?.length ? (
        <div className="text-center py-20 brut-card">
          <Star className="h-12 w-12 text-ink mx-auto mb-4" strokeWidth={2} />
          <p className="font-black uppercase tracking-tight text-lg mb-2">Watchlist vide</p>
          <p className="text-xs font-mono text-ink/60 uppercase">Ajoutez des actions depuis le Screener</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {watchlist.map(entry => <WatchlistCard key={entry.ticker} entry={entry} />)}
        </div>
      )}
    </div>
  )
}
