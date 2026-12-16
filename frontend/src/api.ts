export type User = { id: number; username: string; display_name: string }
export type DocumentSummary = { id: number; title: string; updated_at: string; owner: User; is_owner: boolean }
export type DocumentFull = DocumentSummary & { content_html: string; version: number }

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
  users: () => request<User[]>('/users'),
  me: () => request<User>('/me'),
  login: (username: string) => request<User>('/login', { method: 'POST', body: JSON.stringify({ username }) }),
  logout: () => request<void>('/logout', { method: 'POST' }),
  listDocuments: () => request<DocumentSummary[]>('/documents'),
  createDocument: (title: string) => request<DocumentFull>('/documents', { method: 'POST', body: JSON.stringify({ title }) }),
  getDocument: (id: number) => request<DocumentFull>(`/documents/${id}`),
  updateDocument: (id: number, patch: { title?: string; content_html?: string; base_version?: number }) =>
    request<DocumentFull>(`/documents/${id}`, { method: 'PATCH', body: JSON.stringify(patch) }),
  listShares: (id: number) => request<User[]>(`/documents/${id}/shares`),
  grantShare: (id: number, username: string) =>
    request<User[]>(`/documents/${id}/shares`, { method: 'POST', body: JSON.stringify({ username }) }),
  revokeShare: (id: number, userId: number) => request<User[]>(`/documents/${id}/shares/${userId}`, { method: 'DELETE' }),
  importDocument: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return request<DocumentFull>('/documents/import', { method: 'POST', body: form })
  },
  deleteDocument: (id: number) => request<void>(`/documents/${id}`, { method: 'DELETE' }),
}
