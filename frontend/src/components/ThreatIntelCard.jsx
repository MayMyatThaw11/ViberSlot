import { useTranslation } from 'react-i18next'
export default function ThreatIntelCard({ result }) {
  const { t } = useTranslation(); const item = result?.urls?.[0]
  if (!item) return <div className="result-card intel-card"><div className="card-topline"><span>{t('threatIntel')}</span><span className="muted-value">{t('notSubmitted')}</span></div><h3>APIVoid + IPinfo</h3></div>
  const redirect = item.redirect || {}; const reputation = item.final_apivoid || item.apivoid || {}; const ip = item.ipinfo || {}; const unavailable = t('unavailable', { defaultValue: 'Unavailable' })
  const rows = [[t('finalDomain', { defaultValue: 'Final domain' }), redirect.final_domain], [t('finalIp', { defaultValue: 'Final IP' }), redirect.final_ip], [t('country'), ip.country], [t('isp'), ip.organization], [t('asn'), ip.asn], [t('finalDomainApivoid', { defaultValue: 'Final-domain APIVoid reputation' }), reputation.final_risk_level]]
  return <div className="result-card intel-card"><div className="card-topline"><span>{t('threatIntel')}</span><span className="intel-ready">{redirect.final_destination_verified ? t('verified', { defaultValue: 'Verified' }) : t('inconclusive', { defaultValue: 'Inconclusive' })}</span></div><h3>APIVoid + IPinfo</h3><p className="result-caption">{t('intelSubtitle')}</p><div className="intel-list">{rows.map(([label, data]) => <div className="intel-row" key={label}><span>{label}</span><strong>{data ?? unavailable}</strong></div>)}</div></div>
}
