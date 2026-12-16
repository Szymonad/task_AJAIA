import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, type DocumentSummary } from '../api'

export default function DocList() {
  const [docs, setDocs] = useState<DocumentSummary[]>([])
  const [error, setError] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    api.listDocuments().then(setDocs).catch(e => setError(e.message))
  }, [])

  async function create() {
    try {
      const doc = await api.createDocument('Untitled document')
      navigate(`/doc/${doc.id}`)
    } catch (e) {
      setError((e as Error).message)
    }
  }

  return (
    <main className="page">
      <header className="bar">
        <h1>Documents</h1>
        <button onClick={create}>New document</button>
      </header>
      {error && <p className="error">{error}</p>}
      <ul className="doc-list">
        {docs.map(d => (
          <li key={d.id}>
            <Link to={`/doc/${d.id}`}>{d.title}</Link>
            <span className="muted">{new Date(d.updated_at).toLocaleString()}</span>
          </li>
        ))}
      </ul>
      {docs.length === 0 && !error && <p className="muted">No documents yet.</p>}
    </main>
  )
}
