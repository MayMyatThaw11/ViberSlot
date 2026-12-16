import axios from 'axios'

const apiBaseUrl = (
  import.meta.env.VITE_API_URL ||
  (import.meta.env.DEV
    ? 'http://127.0.0.1:8000'
    : 'https://viberslot-production.up.railway.app')
).replace(/\/+$/, '')

const api = axios.create({
  baseURL: apiBaseUrl,
  headers: { 'Content-Type': 'application/json' },
})

export async function analyzeMessage(message) {
  const response = await api.post('/predict', { message })
  return response.data
}

export const predictMessage = analyzeMessage

export async function generateCyberReport(message, scanResult) {
  const response = await api.post('/generate-report', {
    message,
    scan_result: scanResult,
  }, { responseType: 'blob' })
  return response.data
}

export default api
