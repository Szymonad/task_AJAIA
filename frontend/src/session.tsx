import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { Navigate } from 'react-router-dom'
import { api, type User } from './api'

type Session = { user: User | null; setUser: (u: User | null) => void; loading: boolean }
const SessionContext = createContext<Session>({ user: null, setUser: () => {}, loading: true })

export function SessionProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    api.me().then(setUser).catch(() => setUser(null)).finally(() => setLoading(false))
  }, [])
  return <SessionContext.Provider value={{ user, setUser, loading }}>{children}</SessionContext.Provider>
}

export const useSession = () => useContext(SessionContext)

export function RequireUser({ children }: { children: ReactNode }) {
  const { user, loading } = useSession()
  if (loading) return <p className="page muted">Loading…</p>
  return user ? children : <Navigate to="/login" replace />
}
