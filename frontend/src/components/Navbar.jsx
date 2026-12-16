import ThemeToggle from './ThemeToggle'
import { useTranslation } from 'react-i18next'

export default function Navbar({ darkMode, onToggle, elderMode, onElderToggle }) {
  const { t, i18n } = useTranslation()
  const language = i18n.language === 'mm' ? 'mm' : 'en'
  const awarenessLabel = language === 'mm' ? 'အသိပညာ' : 'Awareness'
  const scannerLabel = language === 'mm' ? 'စစ်ဆေးရန်' : 'Scanner'
  const languageButton = <button className="theme-toggle language-toggle" type="button" aria-label={language === 'en' ? 'Switch to Myanmar' : 'Switch to English'} onClick={() => i18n.changeLanguage(language === 'en' ? 'mm' : 'en')}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h9M8.5 3v2m-3 0c.6 4 3 6.5 6.5 8M12 7c-1 3-3.5 5.5-7 7m9 7 4-10 4 10m-6.5-3h5" /></svg></button>
  const modes = <div className="modes" role="group" aria-label={t('mode')}><button type="button" onClick={() => elderMode && onElderToggle()} aria-pressed={!elderMode}>{t('technicalMode')}</button><button type="button" onClick={() => !elderMode && onElderToggle()} aria-pressed={elderMode}>{t('elderMode')}</button></div>
  return <header className="navbar">
    <div className="brand desktop-brand"><span className="brand-mark" aria-hidden="true" />{t('brand')}</div>
    <div className="mobile-header"><div className="brand"><span className="brand-mark" aria-hidden="true" /><span>{t('brand')}</span></div><div className="mobile-header-actions"><button className="theme-toggle language-toggle" type="button" aria-label={language === 'en' ? 'Switch to Myanmar' : 'Switch to English'} onClick={() => i18n.changeLanguage(language === 'en' ? 'mm' : 'en')}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20ZM2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20" /></svg></button><ThemeToggle darkMode={darkMode} onToggle={onToggle} /></div></div>
    <div className="top-links" aria-label={t('controls')}><a href="#scanner" aria-current={location.hash.startsWith('#awareness') ? undefined : 'page'}>{scannerLabel}</a><a href="#awareness" aria-current={location.hash.startsWith('#awareness') ? 'page' : undefined}>{awarenessLabel}</a></div>
    <nav className="desktop-controls" aria-label={t('controls')}>{modes}{languageButton}<ThemeToggle darkMode={darkMode} onToggle={onToggle} /></nav>
  </header>
}
