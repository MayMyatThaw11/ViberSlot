import { useState } from 'react'
import { useTranslation } from 'react-i18next'

export default function RiskCard({ result }) {
  const { t, i18n } = useTranslation()
  const assessment = result?.risk_assessment || {}
  const riskLevel = assessment.risk_level || 'UNKNOWN'
  const explanationKey = i18n.language === 'mm' ? 'myanmar' : 'english'
  const explanation = result?.explanation?.[explanationKey] || result?.explanation?.english || {}
  const overall = result?.overall_security_assessment?.level || result?.overall_assessment?.level || 'Unknown'
  const isScam = result?.prediction === 'SCAM'
  const warning = overall.includes('High') ? t('warningHigh') : overall === 'Unknown' ? t('warningUnknown') : t('warningMedium')
  const [showDetails, setShowDetails] = useState(false)
  const score = Number(result?.overall_risk_score)
  const components = result?.risk_components || {}
  const displayScore = Number.isFinite(score) ? (Number.isInteger(score) ? String(score) : score.toFixed(2)) : null
  const evidence = result?.evidence_completeness || 'Incomplete URL evidence'
  const redirect = result?.urls?.[0]?.redirect || {}
  const incompleteLabel = t('incompleteEvidence', { defaultValue: i18n.language === 'mm' ? 'URL အချက်အလက် မပြည့်စုံသေးပါ' : 'Incomplete URL evidence' })
  const viewDetails = t('viewDetails', { defaultValue: i18n.language === 'mm' ? 'အသေးစိတ်ကြည့်ရန်' : 'View details' })
  const detailId = 'risk-evidence-details'

  return <div className={`result-card risk-card risk-card-${riskLevel.toLowerCase()}`}>
    <div className="card-topline"><span>{t('riskAssessment')}</span><span className="risk-badge">{overall}</span></div>
    <div className="intel-highlight"><span>{t('messageModel', { defaultValue: 'Message Model Assessment' })}</span><strong>{isScam ? t('scam') : t('legitimate')}</strong></div>
    <div className="intel-highlight"><span>{t('urlReputation', { defaultValue: 'URL Reputation' })}</span><strong>{result?.url_reputation?.final_risk_level || t('unavailable', { defaultValue: 'Unavailable' })}</strong></div>
    <div className="overall-risk-block"><span>{t('overallRisk', { defaultValue: 'OVERALL RISK' })}</span><strong>{displayScore ? `${displayScore} / 100` : t('unavailable', { defaultValue: 'Unavailable' })}</strong><em>{overall}</em></div>
    <div className="intel-highlight"><span>{t('overallAssessment')}</span><strong>{overall}</strong></div>
    <p className="risk-warning">{warning}</p>

    <button type="button" className="risk-disclosure" onClick={() => setShowDetails((value) => !value)} aria-expanded={showDetails} aria-controls={detailId}>
      <span className="risk-disclosure-status"><span className="risk-info-icon" aria-hidden="true">i</span><span>{incompleteLabel}</span></span>
      <span className="risk-disclosure-action"><span>{viewDetails}</span><span className={`risk-chevron ${showDetails ? 'is-open' : ''}`} aria-hidden="true">›</span></span>
    </button>
    <div id={detailId} className={`risk-details-panel ${showDetails ? 'is-open' : ''}`} hidden={!showDetails}>
      <div className="intel-row"><span>{t('finalDestinationStatus', { defaultValue: 'Final destination status' })}</span><strong>{redirect.final_destination_verified ? t('verified', { defaultValue: 'Verified' }) : t('inconclusive', { defaultValue: 'Inconclusive' })}</strong></div>
      <div className="intel-row"><span>{t('missingUrlSignals', { defaultValue: 'Missing URL signals' })}</span><strong>{redirect.final_destination_verified ? t('notDetected', { defaultValue: 'Not detected' }) : t('inconclusive', { defaultValue: 'Inconclusive' })}</strong></div>
      <div className="intel-row"><span>{t('redirectFailureReason', { defaultValue: 'Redirect failure reason' })}</span><strong>{redirect.failure_reason || t('notDetected', { defaultValue: 'Not detected' })}</strong></div>
      <div className="intel-row"><span>{t('evidenceCompleteness', { defaultValue: 'Evidence completeness' })}</span><strong>{evidence}</strong></div>
      {Object.entries(components).filter(([key]) => key !== 'weights' && key !== 'thresholds').map(([key, value]) => <div className="intel-row" key={key}><span>{key.replaceAll('_', ' ')}</span><strong>{value}</strong></div>)}
    </div>

    <div className="risk-explanation"><div><span className="explanation-label">{t('whyResult')}</span><ul>{(explanation.reasons || []).map((x, i) => <li key={`${x}-${i}`}>{x}</li>)}</ul></div><div><span className="explanation-label">{t('whatToDo')}</span><ul>{(explanation.recommendations || []).map((x, i) => <li key={`${x}-${i}`}>{x}</li>)}</ul></div></div>
  </div>
}
