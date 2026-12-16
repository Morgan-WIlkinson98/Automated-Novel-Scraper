# Remove the dead PostgreSQL backend

- **Status:** Pending
- **Type:** Change
- **Issue:** [#53](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/53)
- **Branch:** `feature/53-remove-postgres`

## What changed
`core/database_manager.py` no longer carries a `postgresql` path — `DB_TYPE` accepts only `sqlite` (default) and `firestore`, and any other value fails loudly with a clear error instead of silently falling back to SQLite. The psycopg2-only `dict_factory` helper went with it, the unreachable `# PostgreSQL version` else-branches in `data/storage.py`/`data/export.py`/`rss/rss_watcher.py` were removed (non-SQLite paths now raise a clear `DatabaseError`), `psycopg2-binary` was dropped from `requirements.txt`, and the docs tables were updated.

## Why
The postgres path could never have worked — `?` placeholders throughout the codebase, `conn.row_factory` set on a psycopg2 connection, no schema file, and manifest drift (`psycopg2-binary` absent from `pyproject.toml`). Firestore covers the multi-writer use case, so the dead code only confused readers.
