import { useTranslation } from 'react-i18next'

export default function LanguageSwitcher() {
  const { i18n } = useTranslation()
  return <div className="language-switcher" role="group" aria-label="Language selection"><button type="button" className={i18n.language === 'mm' ? 'active' : ''} onClick={() => i18n.changeLanguage('mm')} aria-pressed={i18n.language === 'mm'}>မြန်မာ</button><button type="button" className={i18n.language === 'en' ? 'active' : ''} onClick={() => i18n.changeLanguage('en')} aria-pressed={i18n.language === 'en'}>English</button></div>
}
