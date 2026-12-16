import { EditorContent, useEditor } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, type DocumentFull } from '../api'

export default function Editor() {
  const id = Number(useParams().id)
  const [doc, setDoc] = useState<DocumentFull | null>(null)
  const [status, setStatus] = useState('')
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

  return (
    <main className="page">
      <header className="bar">
        <Link to="/">← Documents</Link>
        <h1>{doc?.title ?? ''}</h1>
        <span className="muted">{status}</span>
        <button onClick={save}>Save</button>
      </header>
      <EditorContent editor={editor} className="editor" />
    </main>
  )
}
