import { useState } from 'react'
import { useTranslation } from 'react-i18next'

const value = (item, fallback) => item == null || item === '' ? fallback : item

export default function ExtractedUrlCard({ result }) {
  const { t } = useTranslation()
  const [copied, setCopied] = useState('')
  const urls = result?.urls || []
  const copy = async (url) => { try { await navigator.clipboard.writeText(url); setCopied(url) } catch { setCopied('') } }
  if (!urls.length) return <div className="result-card url-card"><div className="card-topline"><span>{t('urlAnalysis')}</span><span className="muted-value">{t('none')}</span></div><h3>{t('noUrl')}</h3><p className="result-caption">{t('noUrlDetails')}</p></div>
  return <div className="result-card url-card"><div className="card-topline"><span>{t('urlAnalysis')}</span><span className="intel-ready">{urls.length} URL(s)</span></div><h3>{t('urlExtracted')}</h3>{urls.map((item) => {
    const redirect = item.redirect || {}
    const reputation = item.final_apivoid || item.apivoid || {}
    const verified = redirect.final_destination_verified === true
    const status = verified ? t('verified', { defaultValue: 'Verified' }) : redirect.failure_reason ? t('inconclusive', { defaultValue: 'Inconclusive' }) : t('unavailable', { defaultValue: 'Unavailable' })
    const submitted = item.submitted_url || item.url // <code>{url}</code> remains display-only; never an href.
    return <div className="url-result" key={item.url}><div className="url-detail"><span>{t('submittedUrl', { defaultValue: 'Submitted URL' })}</span><code>{submitted}</code><button type="button" className="copy-url-button" onClick={() => copy(submitted)}>{copied === submitted ? t('copied', { defaultValue: 'Copied' }) : t('copyUrl', { defaultValue: 'Copy safely' })}</button></div><div className="url-detail"><span>{t('shortenerDomain', { defaultValue: 'Shortener domain' })}</span><strong>{value(item.submitted_domain || item.domain, t('notDetected', { defaultValue: 'Not detected' }))}</strong></div><div className="url-detail"><span>{t('finalDestination', { defaultValue: 'Final destination' })}</span><strong>{value(redirect.final_url, t('inconclusive', { defaultValue: 'Inconclusive' }))}</strong></div><div className="url-status-grid"><div><span>{t('redirectCount', { defaultValue: 'Redirect count' })}</span><strong>{redirect.redirect_count ?? 0}</strong></div><div><span>{t('verification', { defaultValue: 'Verification' })}</span><strong>{status}</strong></div><div><span>{t('urlReputation', { defaultValue: 'URL Reputation' })}</span><strong>{reputation.final_risk_level || (item.is_shortened ? t('shortenerOnly', { defaultValue: 'Shortener reputation only' }) : t('unavailable', { defaultValue: 'Unavailable' }))}</strong></div><div><span>{t('blacklist', { defaultValue: 'Blacklist / Engines' })}</span><strong>{verified ? `${value(reputation.blacklist_detections, t('unavailable', { defaultValue: 'Unavailable' }))} / ${value(reputation.blacklist_engines_count, t('unavailable', { defaultValue: 'Unavailable' }))}` : t('inconclusive', { defaultValue: 'Inconclusive' })}</strong></div></div>{!verified && <p className="risk-warning">{t('inconclusiveDestination', { defaultValue: 'Inconclusive — final destination could not be verified.' })}</p>}{item.is_shortened && <p className="result-caption">{t('shortenerOnly', { defaultValue: 'Shortener reputation only' })}</p>}{copied === submitted && <p className="result-caption">{t('copiedHint', { defaultValue: 'Copied without opening the URL.' })}</p>}</div>
  })}</div>
}
