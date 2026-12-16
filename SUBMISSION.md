# Submission: AI-Native Full Stack Developer Assignment

**Live product:** https://ajaia-docs-hp5x.onrender.com. Sign in as `alice`, `bob` or `carol` (no password). The first load can take about a minute on the free tier.
**Walkthrough video:** see [VIDEO_URL.txt](VIDEO_URL.txt)
**Source:** this folder (also on GitHub: https://github.com/Szymonad/task_AJAIA)

## What is included
| Item | Location |
|---|---|
| Source code | `backend/` (FastAPI), `frontend/` (React + TipTap) |
| Setup and run instructions | [README.md](README.md) |
| Architecture note | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| AI workflow note | [docs/AI_WORKFLOW.md](docs/AI_WORKFLOW.md) |
| Automated tests (31) | `backend/tests/` |
| Deployment config | `Dockerfile`, `render.yaml` |
| Walkthrough video URL | [VIDEO_URL.txt](VIDEO_URL.txt) |

## What works end to end
- Create, rename, edit, delete and reopen documents; formatting persists after refresh.
- Bold, italic, underline, H1–H3, bulleted and numbered lists.
- Debounced autosave with a visible status; conflict detection between collaborators.
- Import of `.txt`, `.md` and `.docx` into a new document (limits stated in the UI).
- Sharing: owner grants or revokes; "My documents" vs "Shared with me"; owner-only delete and share.
- Deployed: Render (Docker) + Neon Postgres.

## What is incomplete or simplified
- Mock authentication (seeded users, no passwords), by design per the brief.
- Concurrent edits are detected and rejected, not merged.
- Images and tables in imported files are dropped.

## Next 2–4 hours
1. Real-time collaboration with Yjs + TipTap Collaboration (replaces the 409 flow with true merging and presence).
2. Viewer vs editor roles in sharing.
3. Alembic migrations, and Playwright E2E tests for the share and conflict flows.
4. Export to PDF and Markdown, plus version history (we already store a version counter).
