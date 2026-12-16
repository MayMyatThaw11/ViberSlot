import { useTranslation } from 'react-i18next'

export default function MessageScanner({ message, onChange, loading }) {
  const { t } = useTranslation()
  return <>
    <label htmlFor="message">{t('pasteMessage')}</label>
    <textarea id="message" value={message} readOnly={loading} aria-required="true"
      onChange={event => onChange(event.target.value)} placeholder={t('messagePlaceholder')} />
  </>
}
