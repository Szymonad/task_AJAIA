import { EditorContent, useEditor } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api, ApiError, type DocumentFull } from '../api'
import ShareDialog from '../components/ShareDialog'
import Toolbar from '../components/Toolbar'

const AUTOSAVE_MS = 800
type SaveState = 'saved' | 'dirty' | 'saving' | 'error' | 'conflict' | 'signed-out'
const SAVE_LABEL: Record<SaveState, string> = {
  saved: 'All changes saved',
  dirty: 'Unsaved changes',
  saving: 'Saving…',
  error: 'Save failed. Will retry on your next edit.',
  conflict: 'Not saved: someone else changed this document.',
  'signed-out': 'Not saved: your session expired.',
}

export default function Editor() {
  const id = Number(useParams().id)
  const navigate = useNavigate()
  const [doc, setDoc] = useState<DocumentFull | null>(null)
  const [title, setTitle] = useState('')
  const [loadError, setLoadError] = useState('')
  const [saveState, setSaveState] = useState<SaveState>('saved')
  const [sharing, setSharing] = useState(false)

  // Refs, not state: the save queue must see current values without re-rendering.
  const timer = useRef<number | undefined>(undefined)
  const latestHtml = useRef('')
  const dirty = useRef(false)
  const version = useRef(0)
  const blocked = useRef(false) // conflict / signed out: stop autosaving until the user acts
  const queue = useRef<Promise<boolean>>(Promise.resolve(true))

  const editor = useEditor({
    extensions: [StarterKit],
    content: '',
    editable: false, // until the document is loaded, so nothing typed early gets overwritten
    onUpdate: ({ editor: e }) => {
      latestHtml.current = e.getHTML()
      dirty.current = true
      if (blocked.current) return
      setSaveState('dirty')
      window.clearTimeout(timer.current)
      timer.current = window.setTimeout(() => void save(), AUTOSAVE_MS)
    },
  })

  // One PATCH at a time, always with the newest HTML and the version it was based on.
  const runSave = useCallback(async (): Promise<boolean> => {
    if (!dirty.current) return true
    if (blocked.current) return false
    dirty.current = false
    setSaveState('saving')
    const sent = latestHtml.current
    try {
      const saved = await api.updateDocument(id, { content_html: sent, base_version: version.current })
      version.current = saved.version
      setSaveState(dirty.current ? 'dirty' : 'saved')
      return !dirty.current
    } catch (e) {
      const status = e instanceof ApiError ? e.status : 0
      if (status === 409 && await isOwnEarlierSave(sent)) {
        // Our previous save landed but its response was lost: not a real conflict.
        setSaveState(dirty.current ? 'dirty' : 'saved')
        if (dirty.current) timer.current = window.setTimeout(() => void save(), AUTOSAVE_MS)
        return !dirty.current
      }
      dirty.current = true
      if (status === 409 || status === 401) blocked.current = true
      setSaveState(status === 409 ? 'conflict' : status === 401 ? 'signed-out' : 'error')
      return false
    }
  }, [id])

  // On 409: if the server already holds exactly what we sent, adopt its version instead of reporting a conflict.
  async function isOwnEarlierSave(sent: string): Promise<boolean> {
    try {
      const current = await api.getDocument(id)
      if (current.content_html !== sent) return false
      version.current = current.version
      return true
    } catch {
      return false
    }
  }

  const save = useCallback(() => {
    window.clearTimeout(timer.current)
    queue.current = queue.current.then(runSave)
    return queue.current
  }, [runSave])

  const load = useCallback(() => {
    api.getDocument(id).then(d => {
      setDoc(d)
      setTitle(d.title)
      version.current = d.version
      latestHtml.current = d.content_html
      dirty.current = false
      blocked.current = false
      setSaveState('saved')
      // emitUpdate: false -> loading content must not trigger an autosave
      editor?.commands.setContent(d.content_html, { emitUpdate: false })
      editor?.setEditable(true, false) // second arg: do not emit an update (it would autosave)
    }).catch(e => setLoadError(e.message))
  }, [id, editor])

  useEffect(load, [load])

  // Leaving the page by any route (browser Back, sign out): flush pending edits.
  useEffect(() => () => {
    window.clearTimeout(timer.current)
    // through the queue, so it never races a PATCH that is already in flight
    if (dirty.current && !blocked.current) void save()
  }, [save])

  useEffect(() => {
    const handler = (e: BeforeUnloadEvent) => { if (dirty.current || saveState === 'saving') e.preventDefault() }
    window.addEventListener('beforeunload', handler)
    return () => window.removeEventListener('beforeunload', handler)
  }, [saveState])

  async function rename() {
    const next = title.trim()
    if (!doc || next === doc.title) return
    if (!next) { setTitle(doc.title); return }
    try {
      const updated = await api.updateDocument(id, { title: next })
      setDoc(d => d && { ...d, title: updated.title })
    } catch (e) {
      setTitle(doc.title)
      setLoadError(`Rename failed: ${(e as Error).message}`)
    }
  }

  async function remove() {
    if (!confirm('Delete this document? This cannot be undone.')) return
    try {
      await api.deleteDocument(id)
      dirty.current = false
      navigate('/')
    } catch (e) {
      setLoadError(`Delete failed: ${(e as Error).message}`)
    }
  }

  async function back() {
    const ok = await save()
    if (!ok && !confirm('Your latest changes are not saved. Leave and lose them?')) return
    dirty.current = false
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
      {saveState === 'conflict' && (
        <div className="banner" role="alert">
          Someone else saved this document while you were editing. Your last changes were not saved.
          Copy anything you need, then <button onClick={load}>Load latest version</button>
        </div>
      )}
      {saveState === 'signed-out' && (
        <div className="banner" role="alert">
          Your session expired. Copy your latest changes, then <Link to="/login">sign in again</Link>.
        </div>
      )}
      {editor && <Toolbar editor={editor} />}
      <EditorContent editor={editor} className="editor" />
      <p className={`muted save-state ${saveState}`} aria-live="polite">{doc ? SAVE_LABEL[saveState] : 'Loading…'}</p>
      {sharing && <ShareDialog docId={id} onClose={() => setSharing(false)} />}
    </main>
  )
}
