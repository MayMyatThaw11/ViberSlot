import { useTranslation } from 'react-i18next'

export default function ElderlyResult({ result }) {
  const { t, i18n } = useTranslation()
  const isScam = result?.prediction === 'SCAM'
  const overall = result?.overall_security_assessment?.level || result?.overall_assessment?.level || 'Unknown'
  const high = overall.includes('High') || isScam
  const low = overall === 'Low Known Risk'
  const mm = i18n.language === 'mm'
  const elderText = (key, english, burmese) => t(key, { defaultValue: mm ? burmese : english })
  const safetyLabel = high ? elderText('elderHighRisk', 'HIGH RISK', 'အန္တရာယ်မြင့်') : low ? elderText('elderLowRisk', 'LOW RISK', 'အန္တရာယ်နည်း') : elderText('elderUseCaution', 'USE CAUTION', 'သတိထားပါ')
  const safetySentence = high ? elderText('elderHighRiskText', 'Do not open links or share personal information.', 'လင့်ခ်များကို မဖွင့်ပါနှင့်၊ ကိုယ်ရေးအချက်အလက်များ မမျှဝေပါနှင့်။') : low ? elderText('elderLowRiskText', 'No known danger was found, but continue to be careful.', 'သိရှိထားသော အန္တရာယ်မတွေ့ရှိသော်လည်း ဆက်လက်သတိထားပါ။') : elderText('elderCautionText', 'Check unexpected requests before taking action.', 'မမျှော်လင့်သော တောင်းဆိုမှုများကို မလုပ်ဆောင်မီ စစ်ဆေးပါ။')
  const classificationSentence = isScam ? t('scamDetected') : t('normalDetected')
  const actions = [
    elderText('elderAction1', 'Do not open the link.', 'လင့်ခ်ကို မဖွင့်ပါနှင့်။'),
    elderText('elderAction2', 'Do not share passwords, codes, or money.', 'စကားဝှက်၊ ကုဒ် သို့မဟုတ် ငွေကြေး မမျှဝေပါနှင့်။'),
    elderText('elderAction3', 'Verify the sender using a trusted phone number.', 'ယုံကြည်ရသော ဖုန်းနံပါတ်ဖြင့် ပေးပို့သူကို စစ်ဆေးပါ။'),
  ]

  return <div className="results-grid elderly-results-grid">
    <div className={`result-card elderly-summary-card ${isScam ? 'is-scam' : 'is-normal'}`}><div className="card-topline"><span>{t('classification')}</span><span className="card-icon">{isScam ? '!' : '✓'}</span></div><div className="prediction-label">{isScam ? t('scam') : t('legitimate')}</div><p className="result-caption">{classificationSentence}</p></div>
    <div className={`result-card elderly-summary-card ${high ? 'is-scam' : 'is-normal'}`}><div className="card-topline"><span>{t('riskLevel')}</span><span className="card-icon">{high ? '!' : 'i'}</span></div><div className="prediction-label">{safetyLabel}</div><p className="result-caption">{safetySentence}</p></div>
    <div className="result-card elderly-action-card"><div className="card-topline"><span>{t('recommendedAction')}</span><span className="recommendation-icon" aria-hidden="true">✓</span></div><div className="recommendation-list">{actions.map((action, index) => <p key={action}><span>{String(index + 1).padStart(2, '0')}</span>{action}</p>)}</div></div>
  </div>
}
