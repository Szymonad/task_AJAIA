# Architecture Note

## Shape
```
Browser (React + TipTap)  ──/api──▶  FastAPI  ──SQLAlchemy──▶  Postgres (Neon) / SQLite (local)
        ▲                               │
        └──── static build served by ───┘   one Docker image on Render
```

| Layer | Files | Responsibility |
|---|---|---|
| Auth | `app/auth.py`, `routes/auth.py` | mock sign-in with a seeded user; signed, httponly session cookie |
| Access | `app/access.py` | the single place that decides who may read, edit or own a document |
| Documents | `routes/documents.py` | CRUD; content saves use compare-and-set on `version` |
| Sharing | `routes/shares.py` | owner-only grant, revoke and list |
| Import | `app/importers.py`, `routes/uploads.py`, `app/limits.py` | file → sanitized HTML → new document |
| Sanitizing | `app/sanitize.py` | nh3 allow-list matching exactly what the editor can produce |
| Editor | `frontend/src/pages/Editor.tsx` | TipTap, save queue, conflict and session handling |

Data model: `users`, `documents(owner_id, title, content_html, version, updated_at)`, `shares(document_id, user_id)` with a unique pair.

## What I prioritized and why
1. **No silent data loss.** An editor that loses text is worse than one with fewer features. Autosave runs as a single queue and flushes on navigation. Every content save carries `base_version`, and the server does an atomic `UPDATE … WHERE version = :base`, so two collaborators can never silently overwrite each other: the second one gets a 409 and a clear banner.
2. **Correct access control, in one place.** `get_document_for(user, id, need)` is used by every route. A stranger gets **404** (document ids are not revealed); a shared user attempting an owner action gets **403**. These rules are covered by tests.
3. **Untrusted input.** HTML is sanitized on the server for every write and every import, because any client can call the API directly. Uploads are capped before they are buffered (ASGI middleware), and `.docx` files are checked for zip bombs before parsing.
4. **A testable deployment early.** A walking skeleton was deployed first; features were added as vertical slices.

## Key decisions
| Decision | Alternatives | Why |
|---|---|---|
| Store content as sanitized HTML | TipTap JSON; Markdown | Imports (.md/.docx) convert naturally to HTML; one format for storage, import and rendering. JSON would be stricter but needs a converter for every import. |
| Optimistic concurrency (version + 409) | Last-write-wins; real-time CRDT (Yjs) | LWW silently loses a collaborator's work. A CRDT is the real answer but far beyond the timebox. 409 is honest and cheap. |
| Mock auth with seeded users | Passwords; OAuth | The brief allows it, and reviewers can test sharing in seconds. The session cookie is still signed, httponly and Secure in production. |
| Import creates a new document | Attachments; import into an existing draft | Most useful for "bring my existing notes in", and simplest to reason about permission-wise. |
| FastAPI + React in one image | Separate frontend host | One URL, no CORS, one deploy. |
| Neon Postgres | SQLite on Render | Render's free disk is ephemeral, so data would vanish on restart. |

## Intentionally left out
- Real-time co-editing and presence: conflicts are detected, not merged.
- Real authentication and user registration.
- Roles beyond owner/editor (e.g. a viewer role).
- Images, tables and attachments.
- DB migrations: the schema is created on startup (`create_all`). Alembic would be the next step before any schema change in production.

## Known limitations
- If two people edit at the same time, the later save is rejected. The user reloads and re-applies their change; there is no merge.
- The free hosting tier sleeps after 15 minutes, so the first request is slow.
