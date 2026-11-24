import { useTranslation } from 'react-i18next'

export default function ExplanationCard({ result }) {
  const { i18n, t } = useTranslation()
  const explanationKey = i18n.language === 'mm' ? 'myanmar' : 'english'
  const explanation = result?.explanation?.[explanationKey] || result?.explanation?.english || {}
  return <div className="result-card explanation-card"><div className="card-topline"><span>{t('explanation')}</span><span className="recommendation-icon">?</span></div><h3>{explanation.title}</h3><p className="explanation-summary">{explanation.summary}</p><div className="explanation-columns"><div><span className="explanation-label">{t('whyResult')}</span><ul>{(explanation.reasons || []).map((reason, index) => <li key={`${reason}-${index}`}>{reason}</li>)}</ul></div><div><span className="explanation-label">{t('whatToDo')}</span><ul>{(explanation.recommendations || []).map((recommendation, index) => <li key={`${recommendation}-${index}`}>{recommendation}</li>)}</ul></div></div></div>
}
