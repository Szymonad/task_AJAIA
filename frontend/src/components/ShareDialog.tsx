import { useEffect, useState } from 'react'
import { api, type User } from '../api'
import { useSession } from '../session'

export default function ShareDialog({ docId, onClose }: { docId: number; onClose: () => void }) {
  const { user: me } = useSession()
  const [allUsers, setAllUsers] = useState<User[]>([])
  const [shared, setShared] = useState<User[]>([])
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.users(), api.listShares(docId)])
      .then(([all, s]) => { setAllUsers(all); setShared(s) })
      .catch(e => setError(e.message))
  }, [docId])

  async function run(action: Promise<User[]>) {
    setError('')
    try { setShared(await action) } catch (e) { setError((e as Error).message) }
  }

  const sharedIds = new Set(shared.map(u => u.id))
  const candidates = allUsers.filter(u => u.id !== me?.id && !sharedIds.has(u.id))

  return (
    <div className="overlay" onClick={onClose}>
      <div className="dialog" role="dialog" aria-label="Share document" onClick={e => e.stopPropagation()}>
        <h2>Share document</h2>
        <p className="muted">People with access can view and edit. Only you can delete or share.</p>
        {error && <p className="error">{error}</p>}
        <ul className="share-list">
          {shared.length === 0 && <li className="muted">Not shared with anyone yet.</li>}
          {shared.map(u => (
            <li key={u.id}>
              <span>{u.display_name} <span className="muted">@{u.username}</span></span>
              <button onClick={() => run(api.revokeShare(docId, u.id))}>Remove</button>
            </li>
          ))}
        </ul>
        {candidates.length > 0 && (
          <div className="share-add">
            {candidates.map(u => (
              <button key={u.id} onClick={() => run(api.grantShare(docId, u.username))}>+ {u.display_name}</button>
            ))}
          </div>
        )}
        <div className="dialog-actions"><button onClick={onClose}>Done</button></div>
      </div>
    </div>
  )
}
