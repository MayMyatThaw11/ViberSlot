import { useTranslation } from 'react-i18next'

const MessageIcon = () => <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5h14v11H9l-4 3V5Z" /><path d="M8 9h8M8 12h5" /></svg>

export default function MessageScanner({ message, onChange }) {
  const { t } = useTranslation()
  return <div className="field-group"><label htmlFor="message"><span className="field-number">01</span> {t('pasteMessage')} <span className="required">{t('required')}</span></label><div className="textarea-wrap"><MessageIcon /><textarea id="message" value={message} onChange={(event) => onChange(event.target.value)} placeholder={t('messagePlaceholder')} /></div><div className="field-note"><CheckIcon /> {t('classificationEnabled')}</div></div>
}

const CheckIcon = () => <svg className="check-svg" viewBox="0 0 16 16" aria-hidden="true"><path d="m3 8 3 3 7-7" /></svg>
