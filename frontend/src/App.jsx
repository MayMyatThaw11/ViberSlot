import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import CircuitBackground from './components/CircuitBackground'
import Awareness from './components/Awareness'
import Navbar from './components/Navbar'
import MessageScanner from './components/MessageScanner'
import ThreatResult from './components/ThreatResult'
import ThreatIntelCard from './components/ThreatIntelCard'
import RiskCard from './components/RiskCard'
import ExtractedUrlCard from './components/ExtractedUrlCard'
import ExplanationCard from './components/ExplanationCard'
import ElderlyResult from './components/ElderlyResult'
import { analyzeMessage, generateCyberReport } from './services/api'
import './App.css'

function App() {
  const { t, i18n } = useTranslation()
  const [darkMode, setDarkMode] = useState(() => localStorage.getItem('viber-sec-theme') === 'dark')
  const [awareness, setAwareness] = useState(() => location.hash.startsWith('#awareness'))
  const language = i18n.language === 'mm' ? 'mm' : 'en'

  useEffect(() => {
    const syncPage = () => setAwareness(location.hash.startsWith('#awareness'))
    window.addEventListener('hashchange', syncPage)
    return () => window.removeEventListener('hashchange', syncPage)
  }, [])
  const [message, setMessage] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [elderMode, setElderMode] = useState(() => localStorage.getItem('viber-mode') === 'elder')
  const [reportLoading, setReportLoading] = useState(false)
  const [reportError, setReportError] = useState('')

  useEffect(() => { localStorage.setItem('viber-sec-theme', darkMode ? 'dark' : 'light') }, [darkMode])
  useEffect(() => { localStorage.setItem('viber-mode', elderMode ? 'elder' : 'technical') }, [elderMode])
  useEffect(() => { document.documentElement.lang = i18n.language === 'mm' ? 'my' : 'en'; document.body.classList.toggle('lang-my', i18n.language === 'mm'); document.body.classList.toggle('lang-en', i18n.language !== 'mm') }, [i18n.language])
  const analyzeThreat = async (event) => {
    event.preventDefault()
    if (loading) return
    setResult(null)
    setReportError('')
    if (!message.trim()) { setError('errorEmpty'); return }
    setLoading(true); setError('')
    try {
      const response = await analyzeMessage(message.trim())
      if (!['SCAM', 'NORMAL'].includes(response?.prediction)) {
        setError('errorApi')
        return
      }
      setResult(response)
    } catch {
      setError('errorApi')
    } finally {
      setLoading(false)
    }
  }

  const handleGenerateReport = async () => {
    setReportLoading(true); setReportError('')
    try {
      const pdfBlob = await generateCyberReport(message.trim(), result)
      const downloadUrl = URL.createObjectURL(pdfBlob); const link = document.createElement('a')
      link.href = downloadUrl; link.download = `${t('reportDownloadName')}_${new Date().toISOString().replace(/[:.]/g, '-')}.pdf`; document.body.appendChild(link); link.click(); link.remove(); URL.revokeObjectURL(downloadUrl)
    } catch { setReportError('reportError') } finally { setReportLoading(false) }
  }

  function updateMessage(value) {
    setMessage(value)
    setError('')
    setReportError('')
    setResult(null)
  }

  return <div className={['app-shell', darkMode && 'dark', elderMode && 'elder'].filter(Boolean).join(' ')}>
    <CircuitBackground />
    <Navbar darkMode={darkMode} onToggle={() => setDarkMode(value => !value)}
      elderMode={elderMode} onElderToggle={() => setElderMode(value => !value)} />
    <div className="workspace-shell">
      <main className="workspace-main">
      {awareness ? <Awareness language={language} /> : <>
      <h1>{t('heroTitle')}</h1>
      <div className="mobile-mode-control"><div className="modes" role="group" aria-label={t('mode')}><button type="button" onClick={() => elderMode && setElderMode(false)} aria-pressed={!elderMode}>{t('technicalMode')}</button><button type="button" onClick={() => !elderMode && setElderMode(true)} aria-pressed={elderMode}>{t('elderMode')}</button></div></div>
      <p className="subtitle">{t('heroSubtitle')}</p>
      <form onSubmit={analyzeThreat} aria-busy={loading}>
        <MessageScanner message={message} onChange={updateMessage} loading={loading} />
        <div className="panel-footer">
          <span className="note">
            <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" /><path d="M12 11v6m0-10v1" /></svg>
            {t('noAutomaticOpen')}
          </span>
          <div className="actions">
            <button type="button" className="clear" disabled={loading} onClick={() => updateMessage('')}>{t('clear')}</button>
            <button className="primary" disabled={loading} type="submit">{t(loading ? 'analyzing' : 'analyze')}</button>
          </div>
        </div>
        {error && <p role="alert">{t(error)}</p>}
      </form>
      {result && <section className="result" aria-labelledby="result-title">
        <h2 id="result-title">{t('analysisComplete')}</h2>
        {elderMode ? <ElderlyResult result={result} /> : <ThreatResult result={result} />}
        <div className="result-footer">
          {!elderMode && <details>
            <summary>
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7" /></svg>
              {t('technicalDetails')}
            </summary>
            <RiskCard result={result} />
            <ExplanationCard result={result} />
            <ExtractedUrlCard result={result} />
            <ThreatIntelCard result={result} />
          </details>}
          <button className="download" type="button" onClick={handleGenerateReport} disabled={reportLoading}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2v14m-6-6 6 6 6-6M3 15v6h18v-6" /></svg>
            {t(reportLoading ? 'generatingReport' : 'generateReport')}
          </button>
        </div>
        {reportError && <p role="alert">{t(reportError)}</p>}
      </section>}
      </>}
      </main>
    </div>
  </div>
}

export default App
