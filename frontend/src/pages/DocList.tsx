import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, type DocumentSummary } from '../api'
import ImportButton from '../components/ImportButton'
import { useSession } from '../session'

function DocSection({ title, docs, empty }: { title: string; docs: DocumentSummary[]; empty: string }) {
  return (
    <section>
      <h2>{title}</h2>
      {docs.length === 0 ? <p className="muted">{empty}</p> : (
        <ul className="doc-list">
          {docs.map(d => (
            <li key={d.id}>
              <Link to={`/doc/${d.id}`}>{d.title}</Link>
              <span className="muted">
                {!d.is_owner && <>Owner: {d.owner.display_name} · </>}
                {new Date(d.updated_at).toLocaleString()}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

export default function DocList() {
  const [docs, setDocs] = useState<DocumentSummary[]>([])
  const [error, setError] = useState('')
  const { user, setUser } = useSession()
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

  async function signOut() {
    await api.logout()
    setUser(null)
  }

  return (
    <main className="page">
      <header className="bar">
        <h1>Documents</h1>
        <span className="muted">{user?.display_name}</span>
        <button onClick={signOut}>Sign out</button>
        <ImportButton onError={setError} />
        <button className="primary" onClick={create}>New document</button>
      </header>
      <p className="muted">Import turns a .txt, .md or .docx file (max 2 MB) into a new editable document. Text, headings (H1–H3), bold, italic, underline and lists are kept; images and tables are not imported.</p>
      {error && <p className="error" role="alert">{error}</p>}
      <DocSection title="My documents" docs={docs.filter(d => d.is_owner)} empty="You have no documents yet." />
      <DocSection title="Shared with me" docs={docs.filter(d => !d.is_owner)} empty="Nothing has been shared with you." />
    </main>
  )
}
