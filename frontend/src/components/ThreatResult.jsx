import { useTranslation } from 'react-i18next'

export default function ThreatResult({ result }) {
  const { t, i18n } = useTranslation()
  const scam = result.prediction === 'SCAM'
  const level = (result.overall_security_assessment || result.overall_assessment)?.level
  const caution = level !== 'Low Known Risk' || result.evidence_completeness === 'Incomplete URL evidence'
  const explanation = (i18n.language === 'mm' && result.explanation?.myanmar) || result.explanation?.english
  const advice = level?.includes('High') || scam ? 'warningHigh' : 'warningMedium'

  return <div role="status">
    <h3 className={scam ? 'danger' : caution ? 'caution' : 'normal'}>
      <svg viewBox="0 0 24 24" aria-hidden="true">
        {scam || caution ? <path d="M10.3 4a2 2 0 0 1 3.4 0l9 15a1.5 1.5 0 0 1-1.3 2H2.6a1.5 1.5 0 0 1-1.3-2Z M12 9v5m0 3v.2" />
          : <><circle cx="12" cy="12" r="10" /><path d="m7 12 3 3 7-7" /></>}
      </svg>
      {t(scam ? 'potentialScam' : 'normalMessage')}
    </h3>
    <p>{explanation?.reasons?.at(-1) || explanation?.summary || t(scam ? 'scamDetected' : 'normalDetected')}</p>
    <p>{!scam && level?.includes('High') ? t('warningHigh') : explanation?.recommendations?.[0] || t(advice)}</p>
  </div>
}
