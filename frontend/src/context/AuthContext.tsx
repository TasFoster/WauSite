import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import api, { tokens } from '../api/client'
import type { User } from '../api/types'

interface AuthState {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, username: string, password: string) => Promise<void>
  logout: () => void
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthState>({} as AuthState)
export const useAuth = () => useContext(AuthContext)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  const refreshUser = async () => {
    if (!tokens.access) { setUser(null); return }
    try {
      const { data } = await api.get<User>('/auth/me/')
      setUser(data)
    } catch {
      setUser(null)
    }
  }

  useEffect(() => { refreshUser().finally(() => setLoading(false)) }, [])

  const login = async (email: string, password: string) => {
    const { data } = await api.post('/auth/token/', { email, password })
    tokens.set(data.access, data.refresh)
    await refreshUser()
  }

  const register = async (email: string, username: string, password: string) => {
    await api.post('/auth/register/', { email, username, password })
    await login(email, password)
  }

  const logout = () => { tokens.clear(); setUser(null) }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  )
}
