import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'

const ACCEPT = '.txt,.md,.docx'
const MAX_MB = 2

export default function ImportButton({ onError }: { onError: (msg: string) => void }) {
  const input = useRef<HTMLInputElement>(null)
  const [busy, setBusy] = useState(false)
  const navigate = useNavigate()

  async function onPick(file: File | undefined) {
    if (!file) return
    onError('')
    if (file.size > MAX_MB * 1024 * 1024) {
      onError(`File is larger than ${MAX_MB} MB`)
      return
    }
    setBusy(true)
    try {
      const doc = await api.importDocument(file)
      navigate(`/doc/${doc.id}`)
    } catch (e) {
      onError(`Import failed: ${(e as Error).message}`)
    } finally {
      setBusy(false)
      if (input.current) input.current.value = ''
    }
  }

  return (
    <>
      <input ref={input} type="file" accept={ACCEPT} hidden onChange={e => onPick(e.target.files?.[0])} />
      <button onClick={() => input.current?.click()} disabled={busy} title={`Supported: ${ACCEPT.replaceAll(',', ', ')} (max ${MAX_MB} MB)`}>
        {busy ? 'Importing…' : 'Import file'}
      </button>
    </>
  )
}
