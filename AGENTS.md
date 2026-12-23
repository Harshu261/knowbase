# KnowBase — Agent Instructions

## Environment & Commands (Windows PowerShell)
- Virtualenv: `.venv\Scripts\activate` (Python 3.12.7)
- Tests: `python -m pytest -v` (runs strictly against `knowbase_test`, never the dev DB)
- Migrations: `alembic current` (current head: `2f38eb9be1ad`)

## Non-Obvious Repo Quirks
- `tests/conftest.py` builds tables from `Base.metadata`, then manually executes SQL to create `documents_content_fts_idx`. Any new custom/expression/vector index added in Alembic must also be mirrored in `conftest.py`.
- `DELETE /document/{document_id}` is currently singular (every other route uses `/documents/...`). Confirm before changing existing route paths.
- `app/main.py` keeps `/documents/search` registered before `/documents/{document_id}` so `"search"` is not parsed as an integer ID.
- `extract_text()` in `app/pdf_service.py` is legacy and unused; `extract_pages()` is the active path.

## Rules (Learning Mode)
- ALWAYS explain your plan and the concept behind each change, then wait for approval before editing files.
- Keep diffs minimal—one small task per run. Do not refactor unrelated files.
- NEVER read, print, or commit `.env`, `uploads/`, or database credentials.
- NEVER install new packages or run `alembic upgrade`/`downgrade` without explicit approval.
- After code changes, run `python -m pytest -v` and summarise what changed and why.
## Docs & Notes
- `docs/` holds personal Obsidian study notes (including `architecture.md`). Treat them as read-only unless explicitly asked to update them.
- Ignore `.obsidian/` files and folders during code searches, plans, and edits.
