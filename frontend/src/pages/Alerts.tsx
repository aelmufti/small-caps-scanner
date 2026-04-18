import { useState } from 'react'
import { Bell, Plus, Trash2, CheckCircle, XCircle, Send } from 'lucide-react'
import { useAlerts, useAlertHistory, useCreateAlert, useDeleteAlert } from '../api/alerts'
import { Spinner } from '../components/ui/Spinner'

const ALERT_TYPE_LABELS: Record<string, string> = {
  top20_entry: 'Entrée Top 20',
  score_change: 'Changement Score',
  price_target: 'Objectif Prix',
  daily_summary: 'Résumé Quotidien',
}

const ALERT_TYPE_DESCRIPTIONS: Record<string, string> = {
  top20_entry: 'Déclenché quand une action entre dans le top 20',
  score_change: 'Déclenché quand le score change de ±15 points',
  price_target: 'Déclenché quand le prix franchit un seuil (configurer via watchlist)',
  daily_summary: 'Résumé quotidien envoyé à 18h00',
}

export function Alerts() {
  const { data: alerts, isLoading: loadingAlerts } = useAlerts()
  const { data: history, isLoading: loadingHistory } = useAlertHistory(undefined, 50)
  const createAlert = useCreateAlert()
  const deleteAlert = useDeleteAlert()

  const [newType, setNewType] = useState<string>('top20_entry')
  const [newTicker, setNewTicker] = useState('')

  function handleCreate() {
    createAlert.mutate({
      alert_type: newType as any,
      ticker: newTicker ? newTicker.toUpperCase() : undefined,
    })
    setNewTicker('')
  }

  return (
    <div className="grid grid-cols-5 gap-6 h-full">
      {/* Left: config */}
      <div className="col-span-2 space-y-4">
        {/* Create alert */}
        <div className="brut-card p-4">
          <h3 className="text-sm font-black uppercase tracking-tight mb-4 flex items-center gap-2 border-b-2 border-ink pb-2">
            <Plus className="h-4 w-4" strokeWidth={3} />
            Créer Alerte
          </h3>
          <div className="space-y-3">
            <div>
              <label className="brut-label block mb-1.5">Type d'alerte</label>
              <select
                value={newType} onChange={e => setNewType(e.target.value)}
                className="brut-input"
              >
                {Object.entries(ALERT_TYPE_LABELS).map(([v, l]) => (
                  <option key={v} value={v}>{l}</option>
                ))}
              </select>
              <p className="text-[11px] font-mono text-ink/60 mt-2 border-l-4 border-ink/30 pl-2">{ALERT_TYPE_DESCRIPTIONS[newType]}</p>
            </div>
            {newType !== 'daily_summary' && (
              <div>
                <label className="brut-label block mb-1.5">Ticker (optionnel)</label>
                <input
                  type="text" value={newTicker} onChange={e => setNewTicker(e.target.value)}
                  placeholder="ex: DLTA, DLTA.PA"
                  className="brut-input"
                />
              </div>
            )}
            <button
              onClick={handleCreate}
              disabled={createAlert.isPending}
              className="brut-btn bg-brut-pink text-white w-full justify-center"
            >
              {createAlert.isPending ? 'Création…' : 'Créer ▸'}
            </button>
          </div>
        </div>

        {/* Active alerts */}
        <div className="brut-card p-4">
          <h3 className="text-sm font-black uppercase tracking-tight mb-3 flex items-center gap-2 border-b-2 border-ink pb-2">
            <Bell className="h-4 w-4" strokeWidth={3} />
            Alertes Actives
          </h3>
          {loadingAlerts ? (
            <div className="flex justify-center py-6"><Spinner size="sm" /></div>
          ) : !alerts?.length ? (
            <p className="text-[11px] font-bold uppercase text-ink/50 text-center py-4">Aucune alerte configurée</p>
          ) : (
            <div className="space-y-2">
              {alerts.map(a => (
                <div key={a.id} className="flex items-center justify-between border-2 border-ink bg-bone p-2">
                  <div>
                    <p className="text-xs font-bold uppercase tracking-wider">{ALERT_TYPE_LABELS[a.alert_type]}</p>
                    {a.ticker && <p className="text-[11px] font-mono font-bold text-ink/70">{a.ticker}</p>}
                  </div>
                  <button onClick={() => deleteAlert.mutate(a.id)} className="border-2 border-ink bg-white p-1.5 hover:bg-brut-red hover:text-white shadow-brut-sm">
                    <Trash2 className="h-3.5 w-3.5" strokeWidth={3} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Right: history */}
      <div className="col-span-3">
        <div className="brut-card overflow-hidden h-full">
          <div className="px-4 py-3 border-b-4 border-ink bg-ink text-bone">
            <h3 className="text-sm font-black uppercase tracking-tight">▸ Historique des Alertes</h3>
          </div>
          {loadingHistory ? (
            <div className="flex justify-center pt-16"><Spinner /></div>
          ) : !history?.length ? (
            <div className="text-center py-20 text-ink/60">
              <Bell className="h-10 w-10 mx-auto mb-3" strokeWidth={2} />
              <p className="font-bold uppercase">Aucune alerte déclenchée</p>
            </div>
          ) : (
            <div className="overflow-auto max-h-[600px]">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-bone">
                  <tr className="text-[10px] font-black uppercase tracking-widest border-b-4 border-ink">
                    <th className="px-4 py-3 text-left">Date</th>
                    <th className="px-4 py-3 text-left">Type</th>
                    <th className="px-4 py-3 text-left">Ticker</th>
                    <th className="px-4 py-3 text-left">Message</th>
                    <th className="px-4 py-3 text-center">
                      <Send className="h-3.5 w-3.5 inline" strokeWidth={3} aria-label="Telegram" />
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((h, i) => (
                    <tr key={h.id} className={`border-b-2 border-ink hover:bg-brut-yellow/30 ${i % 2 === 0 ? 'bg-white' : 'bg-bone'}`}>
                      <td className="px-4 py-3 text-[11px] font-mono font-bold whitespace-nowrap">
                        {new Date(h.triggered_at).toLocaleString('fr-FR', {
                          month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
                        })}
                      </td>
                      <td className="px-4 py-3">
                        <span className="brut-tag bg-brut-cyan">
                          {ALERT_TYPE_LABELS[h.alert_type] || h.alert_type}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-xs font-mono font-black">
                        {h.ticker || '—'}
                      </td>
                      <td className="px-4 py-3 text-xs font-mono text-ink/80 max-w-xs truncate">
                        {h.message}
                      </td>
                      <td className="px-4 py-3 text-center">
                        {h.sent_telegram
                          ? <CheckCircle className="h-4 w-4 text-ink inline" strokeWidth={3} />
                          : <XCircle className="h-4 w-4 text-ink/30 inline" strokeWidth={3} />}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
