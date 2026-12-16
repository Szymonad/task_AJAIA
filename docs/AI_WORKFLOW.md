# AI Workflow Note

## Tools
- **Claude Code (Claude Opus)** as the main pair: planning, implementation, running tests, driving a real browser for end-to-end checks.
- **Independent reviewer agent (Claude Sonnet)**, a separate model with no authorship bias, run after every slice. It was asked for *real bugs with a concrete failure scenario only* and to return product decisions to me instead of making them.
- **Web-fetch agent**: verified Render and Neon free-tier limits from their pricing pages instead of relying on model memory.

## How the work was structured
Walking skeleton first, then vertical slices. Each slice was backend + frontend + tests, then a browser check, a commit and a review.

| Slice | Content |
|---|---|
| S0 | create → edit → save → reopen, end to end, plus the Docker image |
| S1 | mock auth (seeded users), ownership, 404 for foreign documents |
| S2 | sharing (grant/revoke, owner-only management) |
| S3 | rich-text toolbar, debounced autosave, rename, server-side HTML sanitizing |
| S4 | .txt / .md / .docx import |

My role was scope, architecture and trade-off decisions, plus accepting or rejecting findings. The AI wrote most of the code.

## Where AI materially sped things up
- Boilerplate across the stack: FastAPI routes, SQLAlchemy models, React pages, TipTap toolbar, Dockerfile.
- Writing focused tests for the access-control matrix (owner / shared / stranger × read / edit / delete / share).
- A minimal valid `.docx` fixture built by hand from raw OOXML, so no extra dependency was needed for tests.

## What I changed or rejected
- **Rejected SQLite on Render's disk** after checking the docs: the free-tier filesystem is ephemeral, so documents would vanish on every restart. Used Neon Postgres instead.
- **Reviewer finding accepted: autosave races.** The first autosave fired overlapping PATCHes and could overwrite newer text with an older snapshot, while showing "All changes saved". Replaced it with a single save queue.
- **Reviewer decision I made: concurrent edits.** Last-write-wins silently wiped a collaborator's changes. I chose optimistic concurrency (`version` / `base_version` → HTTP 409, plus a conflict banner) over just documenting the limitation.
- **Bug found by my own E2E test, missed by the reviewer and the unit tests:** TipTap's `setEditable(true)` emits an update by default. Simply *opening* a document triggered a save and bumped its version, which would raise false conflicts for collaborators. Fixed with `setEditable(true, false)` and verified in the browser.
- **UI bug found in the browser:** the share dialog rendered *under* the editor (missing `z-index`), so its buttons could not be clicked. Unit tests cannot catch this.

- **Second review round (after S4)** found issues that neither I nor the tests had considered:
  - A **zip bomb**: a 2 MB `.docx` can inflate to gigabytes inside the parser. Fixed with an unpacked-size check.
  - **Uploads spooled to disk before the size check.** Fixed with an ASGI middleware cap.
  - A **race in the version check** (check-then-write). Fixed with an atomic `UPDATE … WHERE version = :base`.
- **Reviewer suggestions I decided on.**
  - Made `base_version` mandatory for content saves, so the API cannot bypass conflict detection.
  - Added recovery for a lost save response, which would otherwise cause a false conflict.
  - Stated the import limits (no images or tables) in the UI.

## How correctness was verified
- **pytest** (in-memory SQLite) covering access control, sharing, revoke, conflict detection, sanitizing (XSS), and import of every format plus rejection paths (wrong type, corrupt docx, empty file, non-UTF-8, over 2 MB, anonymous).
- **Real-browser E2E** after each slice: sign in, create, format, autosave, reload, share, a second user's view, and a forced conflict between two users.
- **Independent review** by a different model after each slice. Findings were triaged; product decisions were escalated to me.
