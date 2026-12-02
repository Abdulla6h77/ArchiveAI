# ArchiveAI

> **Personal learning and knowledge management** — capture technical videos, courses, articles and research, write your own understanding, and export to Obsidian.

ArchiveAI is a local-first full-stack application. PostgreSQL stores application metadata and the learning workflow; Obsidian (via Markdown export) is the permanent knowledge archive. Phase 1 requires **no paid AI API calls** — all learning is manual.

## Features (Phase 1)

- Resource CRUD with types (YouTube, article, course, documentation, other), categories, tags, statuses (To Learn / Learning / Learned / Archived)
- Search, category filtering, status filtering
- Personal understanding editor, key takeaways, questions, practical applications
- Dashboard statistics and today's activity
- One-way Markdown export to an Obsidian vault (YAML frontmatter, category folders, stable filenames, conflict detection)
- Vault path validation and connection status
- Prepared interfaces for future AI feedback, transcript extraction, semantic search, spaced repetition (not implemented)

## Tech Stack

| Layer    | Technology                                    |
| -------- | --------------------------------------------- |
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS 4 |
| Backend  | Python 3.11+, FastAPI, SQLAlchemy, Pydantic   |
| Database | PostgreSQL 15+                                |
| Export   | Local Markdown files into an Obsidian vault   |

## Project Structure

```
ArchiveAI/
├── backend/               # FastAPI application
│   ├── app/
│   │   ├── main.py        # App entrypoint & CORS
│   │   ├── config.py      # Settings
│   │   ├── database.py    # SQLAlchemy engine/session
│   │   ├── models.py      # ORM models
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── scraper.py     # (future) extraction
│   │   ├── ai_processor.py# (future) AI interfaces
│   │   ├── obsidian.py    # Markdown export service
│   │   └── routes/        # API endpoints
│   ├── alembic/           # Database migrations
│   ├── tests/             # pytest suite
│   └── .env.example
└── frontend/              # Next.js application
    └── src/
        ├── app/           # App router pages
        ├── components/    # React components
        └── lib/           # API helpers
```

## Windows Setup

### Prerequisites

- Python 3.11+ (recommended; 3.13 requires build tools)
- Node.js 18+
- PostgreSQL 15+ (local install) **or** Docker (for the database)

### 1. PostgreSQL

**Option A — Local PostgreSQL (recommended on Windows):**

Install PostgreSQL from https://www.postgresql.org/download/windows/. During/after install, ensure the service `postgresql-x64-18` is running and you know the `postgres` user password. Create the database:

```powershell
$env:PGPASSWORD="postgres"
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h 127.0.0.1 -p 5432 -c "CREATE DATABASE archive_ai;"
```

**Option B — Docker:**

```powershell
docker compose up -d
```

This starts Postgres 15 on port 5432 with user/password/db `postgres`/`postgres`/`archive_ai`.

### 2. Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edit .env: set DATABASE_URL, FRONTEND_URL, OBSIDIAN_VAULT_PATH
```

Run migrations:

```powershell
.\venv\Scripts\python -m alembic upgrade head
```

Start the API:

```powershell
.\venv\Scripts\python -m uvicorn app.main:app --reload
```

API: http://localhost:8000 — health check at `/health`.

### 3. Frontend

```powershell
cd frontend
npm install
npm run dev
```

App: http://localhost:3000

### 4. Obsidian vault (optional, for export)

Set `OBSIDIAN_VAULT_PATH` in `backend/.env` to the **absolute path** of your vault folder (or any folder you want notes written to), e.g.:

```
OBSIDIAN_VAULT_PATH=C:\Users\YourName\Documents\ObsidianVault
```

Restart the backend. The dashboard shows vault connection status. Notes are written into category subfolders inside the vault. See "Connecting your actual Obsidian vault" below.

## Environment Variables

| Variable             | Description                                  | Example                                                  |
| -------------------- | -------------------------------------------- | -------------------------------------------------------- |
| `DATABASE_URL`       | PostgreSQL connection string                 | `postgresql://postgres:postgres@localhost:5432/archive_ai` |
| `OPENAI_API_KEY`     | (Phase 2+) OpenAI key — not required Phase 1 | `sk-proj-xxxx`                                           |
| `FRONTEND_URL`       | Frontend origin for CORS                     | `http://localhost:3000`                                  |
| `OBSIDIAN_VAULT_PATH`| Absolute path to your Obsidian vault folder  | `C:\Users\You\Documents\ObsidianVault`                   |

Never commit `.env`.

## Manual End-to-End Test

1. Start Postgres, backend (`uvicorn`) and frontend (`npm run dev`).
2. Open http://localhost:3000.
3. Click **Capture**, paste a video URL, fill in title/category/understanding, set status to **Learned**, save.
4. Open the resource, click **Export to Obsidian**.
5. Verify a Markdown file was created under `<vault>/<category>/<id>-<slug>.md` with YAML frontmatter and your understanding.
6. Re-exporting the same resource without changes should report a **conflict** (no silent overwrite). Use the overwrite confirmation to replace.

## Tests

Backend:

```powershell
cd backend
.\venv\Scripts\python -m pytest
```

Frontend:

```powershell
cd frontend
npm run lint
npx tsc --noEmit
npm run build
```

## Connecting Your Actual Obsidian Vault

1. Open Obsidian and note your vault's folder location (Settings → "Files and links" shows the vault path; or right-click the vault in the vault switcher).
2. Set `OBSIDIAN_VAULT_PATH` in `backend/.env` to that folder's absolute Windows path, e.g. `C:\Users\YourName\Documents\MyVault`.
3. Restart the backend.
4. The dashboard's "Obsidian vault" card should show **Connected**. If not, use the validate input to test a path.
5. Export a resource; the note appears inside the vault under a category folder. Obsidian will index it automatically.
6. Phase 1 is one-way export only — editing in Obsidian will not sync back. Re-exporting requires explicit overwrite to avoid clobbering your edits.

## Implemented Features & Limitations

- ✅ Resource CRUD, search, filtering, dashboard stats
- ✅ Manual learning workflow (no API key needed)
- ✅ One-way Markdown export to Obsidian with conflict detection and path-traversal protection
- ⚠️ AI feedback, transcript extraction, semantic search, spaced repetition: interfaces prepared, not implemented
- ⚠️ No authentication / multi-user (single local user)
- ⚠️ No bidirectional Obsidian sync
- ⚠️ Scraper (Trafilatura) not wired into the UI in Phase 1
- ⚠️ Database auto-creates tables on startup; Alembic migrations provided for formal management
