import ThemeToggle from './ThemeToggle'
import LanguageSwitcher from './LanguageSwitcher'
import { useTranslation } from 'react-i18next'

const Shield = () => <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 5 6v5c0 4.6 2.9 8.4 7 10 4.1-1.6 7-5.4 7-10V6l-7-3Z" /><path d="m9 12 2 2 4-4" /></svg>

export default function Navbar({ darkMode, onToggle, elderMode, onElderToggle }) {
  const { t } = useTranslation()
  return <header className="navbar"><div className="brand"><div className="brand-mark"><Shield /></div><div><strong>{t('brand')}</strong><small>{t('platform')}</small></div></div><nav className="nav-right" aria-label="Application controls"><div className="mode-switcher" role="group" aria-label="Mode selection"><button type="button" className={!elderMode ? 'active' : ''} onClick={() => elderMode && onElderToggle()} aria-pressed={!elderMode}>{t('technicalMode')}</button><button type="button" className={elderMode ? 'active' : ''} onClick={() => !elderMode && onElderToggle()} aria-pressed={elderMode}>{t('elderMode')}</button></div><LanguageSwitcher /><ThemeToggle darkMode={darkMode} onToggle={onToggle} /></nav></header>
}
