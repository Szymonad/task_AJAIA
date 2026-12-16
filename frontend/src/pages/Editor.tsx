import { EditorContent, useEditor } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api, type DocumentFull } from '../api'
import ShareDialog from '../components/ShareDialog'
import Toolbar from '../components/Toolbar'

const AUTOSAVE_MS = 800
type SaveState = 'saved' | 'dirty' | 'saving' | 'error'
const SAVE_LABEL: Record<SaveState, string> = { saved: 'All changes saved', dirty: 'Unsaved changes', saving: 'Saving…', error: 'Save failed, retrying on next edit' }

export default function Editor() {
  const id = Number(useParams().id)
  const navigate = useNavigate()
  const [doc, setDoc] = useState<DocumentFull | null>(null)
  const [title, setTitle] = useState('')
  const [loadError, setLoadError] = useState('')
  const [saveState, setSaveState] = useState<SaveState>('saved')
  const [sharing, setSharing] = useState(false)
  const timer = useRef<number | undefined>(undefined)

  const editor = useEditor({
    extensions: [StarterKit],
    content: '',
    onUpdate: () => {
      setSaveState('dirty')
      window.clearTimeout(timer.current)
      timer.current = window.setTimeout(() => void saveContent(), AUTOSAVE_MS)
    },
  })

  const saveContent = useCallback(async () => {
    if (!editor) return
    window.clearTimeout(timer.current)
    setSaveState('saving')
    try {
      await api.updateDocument(id, { content_html: editor.getHTML() })
      setSaveState('saved')
    } catch {
      setSaveState('error')
    }
  }, [editor, id])

  useEffect(() => {
    api.getDocument(id).then(d => {
      setDoc(d)
      setTitle(d.title)
      // emitUpdate: false -> loading content must not trigger an autosave
      editor?.commands.setContent(d.content_html, { emitUpdate: false })
    }).catch(e => setLoadError(e.message))
  }, [id, editor])

  // Warn before closing the tab with pending edits.
  useEffect(() => {
    const handler = (e: BeforeUnloadEvent) => { if (saveState !== 'saved') e.preventDefault() }
    window.addEventListener('beforeunload', handler)
    return () => window.removeEventListener('beforeunload', handler)
  }, [saveState])

  async function rename() {
    const next = title.trim()
    if (!doc || next === doc.title) return
    if (!next) { setTitle(doc.title); return }
    try {
      setDoc(await api.updateDocument(id, { title: next }))
    } catch (e) {
      setTitle(doc.title)
      setLoadError(`Rename failed: ${(e as Error).message}`)
    }
  }

  async function remove() {
    if (!confirm('Delete this document? This cannot be undone.')) return
    try {
      await api.deleteDocument(id)
      navigate('/')
    } catch (e) {
      setLoadError(`Delete failed: ${(e as Error).message}`)
    }
  }

  async function back() {
    if (saveState !== 'saved') await saveContent()
    navigate('/')
  }

  if (loadError && !doc) {
    return <main className="page"><p className="error">{loadError}</p><Link to="/">← Back to documents</Link></main>
  }

  return (
    <main className="page">
      <header className="bar">
        <button onClick={back}>← Documents</button>
        <input className="title-input" value={title} maxLength={200} aria-label="Document title"
          onChange={e => setTitle(e.target.value)} onBlur={rename}
          onKeyDown={e => { if (e.key === 'Enter') e.currentTarget.blur() }} />
        {doc && !doc.is_owner && <span className="badge">Shared by {doc.owner.display_name}</span>}
        {doc?.is_owner && <button onClick={() => setSharing(true)}>Share</button>}
        {doc?.is_owner && <button onClick={remove}>Delete</button>}
      </header>
      {loadError && <p className="error">{loadError}</p>}
      {editor && <Toolbar editor={editor} />}
      <EditorContent editor={editor} className="editor" />
      <p className={`muted save-state ${saveState}`} aria-live="polite">{SAVE_LABEL[saveState]}</p>
      {sharing && <ShareDialog docId={id} onClose={() => setSharing(false)} />}
    </main>
  )
}
