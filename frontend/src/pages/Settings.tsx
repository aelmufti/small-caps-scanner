import { useState, useEffect } from 'react'
import { Send, RefreshCw, CheckCircle, XCircle, Settings2, Bell, Clock } from 'lucide-react'
import { useSettings, useSaveSettings, useTestTelegram, useScanStatus, useTriggerScan } from '../api/settings'
import { Spinner } from '../components/ui/Spinner'
import type { AppSettings } from '../types/settings'

export function Settings() {
  const { data: settings, isLoading } = useSettings()
  const save = useSaveSettings()
  const testTelegram = useTestTelegram()
  const { data: scanStatus } = useScanStatus()
  const triggerScan = useTriggerScan()

  const [form, setForm] = useState<AppSettings>({
    telegram_bot_token: '',
    telegram_chat_id: '',
    notification_top20_entry: true,
    notification_score_change: true,
    notification_daily_summary: true,
    daily_summary_hour: 18,
    daily_summary_minute: 0,
  })
  const [telegramResult, setTelegramResult] = useState<{ ok: boolean; msg: string } | null>(null)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    if (settings) setForm(settings)
  }, [settings])

  function handleSave() {
    save.mutate(form, {
      onSuccess: () => { setSaved(true); setTimeout(() => setSaved(false), 3000) }
    })
  }

  async function handleTestTelegram() {
    setTelegramResult(null)
    testTelegram.mutate(undefined, {
      onSuccess: () => setTelegramResult({ ok: true, msg: 'Message envoyé!' }),
      onError: (e: any) => setTelegramResult({ ok: false, msg: e.response?.data?.detail || 'Erreur' }),
    })
  }

  if (isLoading) return <div className="flex justify-center pt-16"><Spinner /></div>

  return (
    <div className="max-w-2xl space-y-6">
      {/* Telegram */}
      <div className="brut-card p-6">
        <h2 className="text-lg font-black uppercase tracking-tight mb-4 flex items-center gap-2 border-b-4 border-ink pb-3">
          <div className="border-2 border-ink bg-brut-cyan p-1.5 shadow-brut-sm">
            <Send className="h-4 w-4" strokeWidth={3} />
          </div>
          ▸ Telegram Config
        </h2>
        <div className="space-y-4">
          <div>
            <label className="brut-label block mb-1.5">Token du Bot</label>
            <input
              type="password"
              value={form.telegram_bot_token}
              onChange={e => setForm(f => ({ ...f, telegram_bot_token: e.target.value }))}
              placeholder="123456789:ABCdefGHIjklMNOPqrstuvwxyz"
              className="brut-input"
            />
            <p className="text-[11px] font-mono text-ink/60 mt-1">// Créez un bot via @BotFather</p>
          </div>
          <div>
            <label className="brut-label block mb-1.5">Chat ID</label>
            <input
              type="text"
              value={form.telegram_chat_id}
              onChange={e => setForm(f => ({ ...f, telegram_chat_id: e.target.value }))}
              placeholder="ex: 123456789"
              className="brut-input"
            />
            <p className="text-[11px] font-mono text-ink/60 mt-1">// Obtenez votre ID via @userinfobot</p>
          </div>
          <div className="flex items-center gap-3 flex-wrap">
            <button
              onClick={handleTestTelegram}
              disabled={testTelegram.isPending || !form.telegram_bot_token || !form.telegram_chat_id}
              className="brut-btn"
            >
              {testTelegram.isPending ? <Spinner size="sm" /> : <Send className="h-4 w-4" strokeWidth={3} />}
              Test message
            </button>
            {telegramResult && (
              <div className={`flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider border-2 border-ink px-2 py-1 ${telegramResult.ok ? 'bg-brut-lime' : 'bg-brut-red text-white'}`}>
                {telegramResult.ok ? <CheckCircle className="h-4 w-4" strokeWidth={3} /> : <XCircle className="h-4 w-4" strokeWidth={3} />}
                {telegramResult.msg}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Notifications */}
      <div className="brut-card p-6">
        <h2 className="text-lg font-black uppercase tracking-tight mb-4 flex items-center gap-2 border-b-4 border-ink pb-3">
          <div className="border-2 border-ink bg-brut-pink p-1.5 shadow-brut-sm">
            <Bell className="h-4 w-4 text-white" strokeWidth={3} />
          </div>
          ▸ Préférences
        </h2>
        <div className="space-y-3">
          {[
            { key: 'notification_top20_entry' as const, label: 'Entrée Top 20', desc: 'Notifié quand une action entre dans le top 20' },
            { key: 'notification_score_change' as const, label: 'Changement Score', desc: 'Notifié quand le score change de ±15 points' },
            { key: 'notification_daily_summary' as const, label: 'Résumé Quotidien', desc: 'Top 10 envoyé chaque soir à 18h00' },
          ].map(({ key, label, desc }) => (
            <label key={key} className="flex items-start gap-3 cursor-pointer border-2 border-ink bg-white p-3 hover:bg-brut-yellow shadow-brut-sm">
              <input
                type="checkbox"
                checked={form[key]}
                onChange={e => setForm(f => ({ ...f, [key]: e.target.checked }))}
                className="mt-0.5 h-4 w-4 accent-ink"
              />
              <div>
                <p className="text-sm font-black uppercase tracking-tight">{label}</p>
                <p className="text-[11px] font-mono text-ink/70">{desc}</p>
              </div>
            </label>
          ))}
        </div>
      </div>

      {/* Scan */}
      <div className="brut-card p-6">
        <h2 className="text-lg font-black uppercase tracking-tight mb-4 flex items-center gap-2 border-b-4 border-ink pb-3">
          <div className="border-2 border-ink bg-brut-yellow p-1.5 shadow-brut-sm">
            <Clock className="h-4 w-4" strokeWidth={3} />
          </div>
          ▸ Scan Quotidien
        </h2>
        <div className="space-y-4">
          <div className={`flex items-center gap-3 border-2 border-ink p-3 ${scanStatus?.running ? 'bg-brut-cyan' : 'bg-brut-lime'}`}>
            <div className={`w-3 h-3 border-2 border-ink ${scanStatus?.running ? 'bg-white animate-pulse' : 'bg-ink'}`} />
            <div className="min-w-0">
              <p className="text-sm font-black uppercase tracking-tight">{scanStatus?.running ? 'Scan en cours…' : 'Prêt'}</p>
              {scanStatus?.last_run && (
                <p className="text-[11px] font-mono font-bold">
                  Last: {new Date(scanStatus.last_run + 'Z').toLocaleString('fr-FR')}
                </p>
              )}
              {scanStatus?.last_result?.['error'] && (
                <p className="text-[11px] font-mono font-bold bg-brut-red text-white px-1 mt-1 inline-block">ERROR: {String(scanStatus.last_result['error'])}</p>
              )}
              {scanStatus?.last_result?.tickers_scored != null && (
                <p className="text-[11px] font-mono font-bold">
                  ▸ {String(scanStatus.last_result['tickers_scored'])} actions scorées
                </p>
              )}
            </div>
          </div>

          <p className="text-[11px] font-mono border-l-4 border-ink pl-3 py-1">
            Le scan automatique se lance tous les jours à <strong className="bg-brut-yellow px-1">17h35 (Paris)</strong>, après la clôture d'Euronext.
          </p>

          <button
            onClick={() => triggerScan.mutate()}
            disabled={triggerScan.isPending || scanStatus?.running}
            className="brut-btn bg-brut-pink text-white"
          >
            {triggerScan.isPending || scanStatus?.running
              ? <><Spinner size="sm" /> Scan en cours…</>
              : <><RefreshCw className="h-4 w-4" strokeWidth={3} /> Lancer Scan Manuel</>
            }
          </button>
        </div>
      </div>

      {/* About */}
      <div className="brut-card p-6 bg-bone">
        <h2 className="text-lg font-black uppercase tracking-tight mb-3 flex items-center gap-2 border-b-2 border-ink pb-2">
          <Settings2 className="h-5 w-5" strokeWidth={3} />
          ▸ À Propos
        </h2>
        <div className="text-[11px] font-mono space-y-1">
          <p>// Sources: Yahoo Finance (yfinance) · Euronext</p>
          <p>// Univers: ~95 small caps françaises et européennes</p>
          <p>// Score: Valeur 25% · Croissance 25% · Qualité 30% · Momentum 20%</p>
          <p>// PEA-PME: art. 163 quinquies D du CGI</p>
        </div>
      </div>

      {/* Save button */}
      <div className="flex items-center gap-3">
        <button
          onClick={handleSave}
          disabled={save.isPending}
          className="brut-btn bg-ink text-bone shadow-brut hover:shadow-brut-lg text-base px-6 py-3"
        >
          {save.isPending ? 'Enregistrement…' : '▸ Enregistrer'}
        </button>
        {saved && (
          <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider border-2 border-ink bg-brut-lime px-2 py-1.5 shadow-brut-sm">
            <CheckCircle className="h-4 w-4" strokeWidth={3} />
            Sauvegardé
          </div>
        )}
      </div>
    </div>
  )
}
