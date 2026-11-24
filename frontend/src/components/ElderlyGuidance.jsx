import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { buildElderlyGuidance } from '../utils/elderlyGuidance'

const CheckIcon = () => <svg className="guidance-check" viewBox="0 0 16 16" aria-hidden="true"><path d="m3 8 3 3 7-7" /></svg>

export default function ElderlyGuidance({ result }) {
  const { t, i18n } = useTranslation()
  const [helpOpen, setHelpOpen] = useState(false)
  const guidance = buildElderlyGuidance(result)
  const language = i18n.language === 'mm' ? 'mm' : 'en'
  const text = (key) => t(`elderly.${key}`, { defaultValue: language === 'mm' ? key : key })
  return <section className="result-card elderly-guidance-panel" aria-labelledby="elderly-guidance-title">
    <div className="card-topline"><span>{text('label')}</span><button type="button" className="guidance-help" onClick={() => setHelpOpen((value) => !value)} aria-label={text('helpLabel')} aria-expanded={helpOpen}>?</button></div>
    <h3 id="elderly-guidance-title">{text('title')}</h3>
    <p className="guidance-summary">{text(guidance.summary)}</p>
    {helpOpen && <p className="guidance-help-text">{text('helpText')}</p>}
    <div className="guidance-columns"><div><h4>{text('whyFlagged')}</h4><ul>{guidance.detectedReasons.map((reason) => <li key={reason}><CheckIcon /> <span>{text(reason)}</span></li>)}</ul></div><div><h4>{text('whatToDo')}</h4><ul>{guidance.recommendedActions.map((action) => <li key={action}><CheckIcon /> <span>{text(action)}</span></li>)}</ul></div></div>
  </section>
}
