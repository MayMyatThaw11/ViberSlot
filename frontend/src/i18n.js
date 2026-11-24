import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import en from './locales/en.json'
import mm from './locales/mm.json'
import elderlyEn from './locales/elderlyEn.json'
import elderlyMm from './locales/elderlyMm.json'

i18n.use(initReactI18next).init({
  resources: { en: { translation: { ...en, elderly: elderlyEn } }, mm: { translation: { ...mm, elderly: elderlyMm } } },
  lng: localStorage.getItem('viber-language') || 'en',
  fallbackLng: 'en',
  interpolation: { escapeValue: false },
})

i18n.on('languageChanged', (language) => {
  localStorage.setItem('viber-language', language)
  document.documentElement.lang = language === 'mm' ? 'my' : 'en'
  document.body.classList.toggle('lang-my', language === 'mm')
  document.body.classList.toggle('lang-en', language !== 'mm')
})

export default i18n
