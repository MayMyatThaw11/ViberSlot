import { useTranslation } from 'react-i18next'

export default function LanguageSwitcher() {
  const { t, i18n } = useTranslation()
  return <select aria-label={t('language')} value={i18n.language}
    onChange={event => i18n.changeLanguage(event.target.value)}>
    <option value="en" lang="en">English</option>
    <option value="mm" lang="my">မြန်မာ</option>
  </select>
}
