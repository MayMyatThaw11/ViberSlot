import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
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
