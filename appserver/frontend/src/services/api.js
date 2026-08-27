import axios from 'axios'

const getBaseURL = () => {
  if (import.meta.env.QCLI_API_BASE_URL) {
    return import.meta.env.QCLI_API_BASE_URL
  }
  if (typeof window !== 'undefined' && window.location.pathname.includes('-wui')) {
    // Automatically routes to /cirilo/ on the same origin (e.g. http://172.17.100.14:3807/cirilo/)
    return `${window.location.origin}/cirilo/`
  }
  return 'http://127.0.0.1:8000/'
}

const api = axios.create({
  baseURL: getBaseURL(),
})

export default api

