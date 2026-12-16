export type DocumentSummary = { id: number; title: string; updated_at: string }
export type DocumentFull = DocumentSummary & { content_html: string }

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = init.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }
  const res = await fetch(`/api${path}`, { credentials: 'same-origin', ...init, headers })
  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = await res.json()
      detail = typeof body.detail === 'string' ? body.detail : 'Invalid input'
    } catch { /* non-JSON error body */ }
    throw new ApiError(res.status, detail)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}

export const api = {
  listDocuments: () => request<DocumentSummary[]>('/documents'),
  createDocument: (title: string) => request<DocumentFull>('/documents', { method: 'POST', body: JSON.stringify({ title }) }),
  getDocument: (id: number) => request<DocumentFull>(`/documents/${id}`),
  updateDocument: (id: number, patch: { title?: string; content_html?: string }) =>
    request<DocumentFull>(`/documents/${id}`, { method: 'PATCH', body: JSON.stringify(patch) }),
  deleteDocument: (id: number) => request<void>(`/documents/${id}`, { method: 'DELETE' }),
}
