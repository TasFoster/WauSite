import axios from 'axios'

const ACCESS = 'wau_access'
const REFRESH = 'wau_refresh'

export const tokens = {
  get access() { return localStorage.getItem(ACCESS) },
  get refresh() { return localStorage.getItem(REFRESH) },
  set(access: string, refresh?: string) {
    localStorage.setItem(ACCESS, access)
    if (refresh) localStorage.setItem(REFRESH, refresh)
  },
  clear() { localStorage.removeItem(ACCESS); localStorage.removeItem(REFRESH) },
}

const api = axios.create({ baseURL: '/api/v1' })

api.interceptors.request.use((config) => {
  if (tokens.access) {
    config.headers.Authorization = `Bearer ${tokens.access}`
  }
  return config
})

// On 401, try a single refresh, then replay the original request.
let refreshing: Promise<string | null> | null = null

api.interceptors.response.use(
  (r) => r,
  async (error) => {
    const original = error.config
    if (error.response?.status === 401 && !original._retry && tokens.refresh) {
      original._retry = true
      if (!refreshing) {
        refreshing = axios
          .post('/api/v1/auth/token/refresh/', { refresh: tokens.refresh })
          .then((res) => {
            tokens.set(res.data.access, res.data.refresh)
            return res.data.access as string
          })
          .catch(() => { tokens.clear(); return null })
          .finally(() => { refreshing = null })
      }
      const newAccess = await refreshing
      if (newAccess) {
        original.headers.Authorization = `Bearer ${newAccess}`
        return api(original)
      }
    }
    return Promise.reject(error)
  },
)

export default api
