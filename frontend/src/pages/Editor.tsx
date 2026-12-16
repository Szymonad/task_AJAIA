import { EditorContent, useEditor } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api, type DocumentFull } from '../api'
import ShareDialog from '../components/ShareDialog'

export default function Editor() {
  const id = Number(useParams().id)
  const [doc, setDoc] = useState<DocumentFull | null>(null)
  const [status, setStatus] = useState('')
  const [sharing, setSharing] = useState(false)
  const navigate = useNavigate()
  const editor = useEditor({ extensions: [StarterKit], content: '' })

  useEffect(() => {
    api.getDocument(id).then(d => {
      setDoc(d)
      editor?.commands.setContent(d.content_html)
    }).catch(e => setStatus(e.message))
  }, [id, editor])

  async function save() {
    if (!editor) return
    setStatus('Saving…')
    try {
      await api.updateDocument(id, { content_html: editor.getHTML() })
      setStatus('Saved')
    } catch (e) {
      setStatus(`Save failed: ${(e as Error).message}`)
    }
  }

  async function remove() {
    if (!confirm('Delete this document? This cannot be undone.')) return
    try {
      await api.deleteDocument(id)
      navigate('/')
    } catch (e) {
      setStatus(`Delete failed: ${(e as Error).message}`)
    }
  }

  return (
    <main className="page">
      <header className="bar">
        <Link to="/">← Documents</Link>
        <h1>{doc?.title ?? ''}</h1>
        <span className="muted">{status}</span>
        {doc && !doc.is_owner && <span className="badge">Shared by {doc.owner.display_name}</span>}
        {doc?.is_owner && <button onClick={() => setSharing(true)}>Share</button>}
        {doc?.is_owner && <button onClick={remove}>Delete</button>}
        <button onClick={save}>Save</button>
      </header>
      {sharing && <ShareDialog docId={id} onClose={() => setSharing(false)} />}
      <EditorContent editor={editor} className="editor" />
    </main>
  )
}
