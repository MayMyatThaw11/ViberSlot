import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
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
    if (!message.trim()) { setError(t('errorEmpty')); return }
    setLoading(true); setError('')
    try { setResult(await analyzeMessage(message.trim())) } catch { setError(t('errorApi')) } finally { setLoading(false) }
  }

  const handleGenerateReport = async () => {
    setReportLoading(true); setReportError('')
    try {
      const pdfBlob = await generateCyberReport(message.trim(), result)
      const downloadUrl = URL.createObjectURL(pdfBlob); const link = document.createElement('a')
      link.href = downloadUrl; link.download = `${t('reportDownloadName')}_${new Date().toISOString().replace(/[:.]/g, '-')}.pdf`; document.body.appendChild(link); link.click(); link.remove(); URL.revokeObjectURL(downloadUrl)
    } catch { setReportError(t('reportError')) } finally { setReportLoading(false) }
  }

  return <div className={`app-shell ${darkMode ? 'dark' : ''}`}><div className="background-effects" aria-hidden="true" />
    <Navbar darkMode={darkMode} onToggle={() => setDarkMode((value) => !value)} elderMode={elderMode} onElderToggle={() => setElderMode((value) => !value)} />
    <main className="dashboard-content">
      <section className="hero-block"><div className="eyebrow"><span className="pulse-dot" /> {t('liveAnalysis')}</div><h1>{t('heroTitle')}</h1><p>{t('heroSubtitle')}</p></section>
      <form className="analysis-panel" onSubmit={analyzeThreat}><div className="panel-heading"><div><span className="section-kicker">{t('workspace')}</span><h2>{t('inspectThreat')}</h2></div><span className="secure-badge"><ShieldIcon /> {t('secureChannel')}</span></div><MessageScanner message={message} onChange={setMessage} /><div className="scanner-meta"><span><CheckIcon /> {t('fullContext')}</span><span className="char-count">{message.length} {t('characters')}</span></div><div className="panel-footer"><div className="privacy-note"><LockIcon /> {t('privacy')}</div><button className="analyze-button" type="submit" disabled={loading}>{loading ? <><span className="spinner" /> {t('analyzing')}</> : <>{t('analyze')} <ArrowIcon /></>}</button></div>{error && <div className="error-message" role="alert">{error}</div>}</form>
      {result ? <section className={`results-section result-enter ${elderMode ? 'elder-mode' : ''}`}><div className="results-header"><div><span className="section-kicker">{t('analysisComplete')}</span><h2>{elderMode ? t('simpleSummary') : t('threatAssessment')}</h2></div><span className="scan-time"><span className="pulse-dot" /> {t('scanFinished')}</span></div>{elderMode ? <ElderlyResult result={result} /> : <div className="results-grid"><ThreatResult result={result} /><ExtractedUrlCard result={result} /><ThreatIntelCard result={result} /><RiskCard result={result} /><ExplanationCard result={result} /></div>}<div className="report-action"><button className="report-generate-button" type="button" onClick={handleGenerateReport} disabled={reportLoading}>{reportLoading ? t('generatingReport') : t('generateReport')}</button>{reportError && <div className="error-message" role="alert">{reportError}</div>}</div></section> : <section className="empty-state"><div className="empty-icon"><ScanIcon /></div><div><span className="section-kicker">{t('emptyKicker')}</span><h3>{t('emptyTitle')}</h3><p>{t('emptyText')}</p></div></section>}
    </main><footer><span>{t('brand')}</span><span>ML ENGINE <b className="status-dot" /> {t('online')}</span><span>v1.0.0 · {t('secureAnalytics')}</span></footer>
  </div>
}

const ShieldIcon = () => <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 5 6v5c0 4.6 2.9 8.4 7 10 4.1-1.6 7-5.4 7-10V6l-7-3Z" /><path d="m9 12 2 2 4-4" /></svg>
const LockIcon = () => <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10" width="14" height="10" rx="2" /><path d="M8 10V7a4 4 0 0 1 8 0v3" /></svg>
const ArrowIcon = () => <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6" /></svg>
const ScanIcon = () => <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6" /><path d="m16 16 4 4M8 11h6M11 8v6" /></svg>
const CheckIcon = () => <svg className="check-svg" viewBox="0 0 16 16" aria-hidden="true"><path d="m3 8 3 3 7-7" /></svg>


export default App
