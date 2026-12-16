import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, type User } from '../api'
import { useSession } from '../session'

export default function Login() {
  const [users, setUsers] = useState<User[]>([])
  const [error, setError] = useState('')
  const { setUser } = useSession()
  const navigate = useNavigate()

  useEffect(() => {
    api.users().then(setUsers).catch(e => setError(e.message))
  }, [])

  async function signIn(username: string) {
    try {
      setUser(await api.login(username))
      navigate('/')
    } catch (e) {
      setError((e as Error).message)
    }
  }

  return (
    <main className="page narrow">
      <h1>Sign in</h1>
      <p className="muted">Demo accounts, no password. Use two browsers (or a private window) to try sharing.</p>
      {error && <p className="error">{error}</p>}
      <div className="stack">
        {users.map(u => (
          <button key={u.id} className="account" onClick={() => signIn(u.username)}>
            <strong>{u.display_name}</strong> <span className="muted">@{u.username}</span>
          </button>
        ))}
      </div>
    </main>
  )
}
