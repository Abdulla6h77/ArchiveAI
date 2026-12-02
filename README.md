# ArchiveAI

**A local-first workspace for learning, notes, and knowledge—connected to Obsidian.**

ArchiveAI helps you save technical videos, courses, articles, documentation, and research in one place. Write your own understanding, track what you have learned, and export clean Markdown notes directly into your Obsidian vault.

Your metadata and learning workflow live in PostgreSQL. Your permanent notes live in Obsidian.

---

## Features

- Capture resources with title, source URL, type, category, and tags
- Organize learning with four statuses: To Learn, Learning, Learned, Archived
- Write your own understanding, key takeaways, questions, and practical application ideas
- Search across titles, URLs, and notes
- Filter by status, category, and resource type
- Dashboard statistics and recent activity
- Export resources to Obsidian as Markdown notes with YAML frontmatter
- Safe exports: stable filenames, category folders, conflict detection, and path traversal protection
- Responsive interface with sidebar navigation

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS 4 |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL |
| Notes | Obsidian vault (Markdown export) |

---

## Project Structure

```text
ArchiveAI/
├── backend/
│   ├── app/
│   │   ├── main.py          # App entrypoint and CORS
│   │   ├── config.py        # Settings
│   │   ├── database.py      # Engine and sessions
│   │   ├── models.py        # Database models
│   │   ├── schemas.py       # Request and response schemas
│   │   ├── obsidian.py      # Markdown export service
│   │   └── routes/          # API endpoints
│   ├── alembic/             # Database migrations
│   ├── tests/               # Backend tests
│   └── .env.example
├── frontend/
│   ├── src/app/             # Pages
│   ├── src/components/      # UI components
│   └── src/lib/             # API client
└── docker-compose.yml       # Local PostgreSQL
```

---

## Getting Started

### Prerequisites

- Python 3.11 or newer (3.11 recommended)
- Node.js 18 or newer
- PostgreSQL 15 or newer, or Docker Desktop

### 1. Database

**Local PostgreSQL:**

```powershell
$env:PGPASSWORD = "postgres"
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h 127.0.0.1 -c "CREATE DATABASE archive_ai;"
```

**Docker:**

```powershell
docker compose up -d
```

### 2. Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` with your database URL and vault path, then run migrations:

```powershell
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`.

### 3. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

If your backend runs on a different port, create `frontend/.env.local`:

```text
NEXT_PUBLIC_API_URL=http://localhost:8001
```

---

## Configuration

Edit `backend/.env`:

| Variable | Description | Example |
| --- | --- | --- |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/archive_ai` |
| `FRONTEND_URL` | Frontend origin used for CORS | `http://localhost:3000` |
| `OBSIDIAN_VAULT_PATH` | Absolute path to your Obsidian vault | `C:\Users\You\Documents\MyVault` |
| `OPENAI_API_KEY` | Optional, reserved for future use | `sk-proj-xxxx` |

Never commit `.env`. Only `.env.example` is tracked.

---

## Obsidian Setup

1. Find your vault folder path in Obsidian.
2. Set `OBSIDIAN_VAULT_PATH` in `backend/.env` to that folder's absolute path.
3. Restart the backend.
4. The dashboard shows the vault connection status.
5. Export a resource from its detail page.

Notes are written to `<vault>/<category>/<id>-<title>.md` with YAML frontmatter and sections for understanding, takeaways, questions, and practical applications.

Existing notes are never silently overwritten. Re-exporting the same resource reports a conflict unless overwrite is explicitly confirmed.

---

## Usage

1. Open the app and use **Capture** to add a URL or create a resource manually.
2. Open the resource and write your own understanding.
3. Change the status to **Learned** when finished.
4. Click **Export to Obsidian** to save the note in your vault.
5. Use **Library** to search and filter everything you have saved.

---

## Tests

Backend:

```powershell
cd backend
python -m pytest
```

Frontend:

```powershell
cd frontend
npm run lint
npx tsc --noEmit
npm run build
```

---

## License

MIT
