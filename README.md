# Docs: a lightweight collaborative document editor

A small full-stack take on Google Docs: create, format, autosave, import and share documents.

**Live demo:** https://ajaia-docs-hp5x.onrender.com
> Hosted on Render's free tier. The first request after ~15 min of inactivity can take **about a minute** while the instance wakes up.

## Test accounts
No passwords. Pick an account on the sign-in screen.

| User | Use it for |
|---|---|
| Alice Owner (`alice`) | create a document and share it |
| Bob Builder (`bob`) | see it under "Shared with me" and edit it |
| Carol Reviewer (`carol`) | a user with no access (gets 404) |

To try sharing, sign in as Alice in one browser and as Bob in another one (or a private window).

## Features
- **Documents:** create, rename (click the title), edit, delete (owner only), reopen after refresh.
- **Rich text (TipTap):** bold, italic, underline, H1–H3, bulleted and numbered lists. Keyboard shortcuts work.
- **Autosave:** 800 ms after typing stops, one request at a time. The status shows "All changes saved".
- **Conflict detection:** if a collaborator saved in the meantime, your save is rejected (HTTP 409) instead of silently overwriting theirs. A banner offers "Load latest version".
- **File import:** `.txt`, `.md` or `.docx` (max 2 MB) becomes a new editable document. Text, headings H1–H3, bold, italic, underline and lists are kept. **Images and tables are not imported.**
- **Sharing:** the owner grants or revokes access per user. Shared users can view, edit and rename; only the owner can delete or manage sharing. The list separates "My documents" from "Shared with me".

## Run locally
Requirements: Python 3.12+ and Node 20+.

```bash
# backend
cd backend
python -m venv .venv
.venv/Scripts/activate        # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements-lock.txt
uvicorn app.main:app --reload --port 8000

# frontend (second terminal)
cd frontend
npm ci
npm run dev                   # http://localhost:5173, proxies /api to :8000
```

By default the app uses SQLite (`backend/data.db`). Set `DATABASE_URL` to use Postgres. Demo users are seeded on startup.

Single-process mode (as in production): run `npm run build` in `frontend/`, then `uvicorn app.main:app` serves the built app at http://localhost:8000.

## Tests
```bash
cd backend
pytest -q
```
31 tests cover access control (owner / shared / stranger), sharing and revoke, conflict detection, HTML sanitizing (XSS), and import of each format plus rejection paths (wrong type, corrupt or zip-bomb .docx, empty, non-UTF-8, oversize, too long once converted, anonymous).

## Configuration
| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./data.db` | `postgres://…` URLs are accepted as-is (Neon, Render) |
| `SECRET_KEY` | dev value | signs the session cookie; **set it in production** |
| `COOKIE_SECURE` | `false` | `true` behind HTTPS |

## Deployment
One Docker image (`Dockerfile`): the React app is built and then served by FastAPI. `render.yaml` defines a Render free web service. The database is Neon's free Postgres, because Render's free filesystem is ephemeral and SQLite data would be lost on every restart.

## Docs
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): what I prioritized and why
- [docs/AI_WORKFLOW.md](docs/AI_WORKFLOW.md): how AI was used and verified
- [SUBMISSION.md](SUBMISSION.md): what is included, what works, what's next
