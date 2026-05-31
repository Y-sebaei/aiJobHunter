# AI Job Hunter

> Aggregates remote software jobs from multiple sources, scores them against your profile with a local LLM, drafts a tailored cover letter for every match, and surfaces it all on a clean dashboard.

Why most job search tools fall short: they show you everything. This one only shows what actually fits — and gives you the first draft of the cover letter so you can apply in two minutes.

---

## Demo

| Dashboard | Job Detail |
| --- | --- |
| ![Dashboard](docs/dashboard.png) | ![Detail](docs/detail.png) |

> *Screenshots will go in `docs/` after first run.*

---

## How it works

```
┌──────────────┐  ┌──────────────────┐  ┌──────────┐
│ RemoteOK API │  │ WeWorkRemotely   │  │  Future  │
│              │  │ (RSS)            │  │  source  │
└──────┬───────┘  └────────┬─────────┘  └────┬─────┘
       │                   │                  │
       └───────────────────┼──────────────────┘
                           ▼
                 ┌──────────────────┐
                 │ FastAPI backend  │
                 │   - dedupe       │
                 │   - normalize    │
                 └────────┬─────────┘
                          │
                          ▼
                 ┌──────────────────┐    ┌─────────────────┐
                 │ AI score (1-10)  │ ──▶│ Ollama (local)  │
                 │ + cover letter   │    │ qwen2.5:0.5b    │
                 └────────┬─────────┘    └─────────────────┘
                          │
                          ▼
                 ┌──────────────────┐
                 │ SQLite           │
                 └────────┬─────────┘
                          │
                          ▼
                 ┌──────────────────┐
                 │ Next.js          │ ◀── http://localhost:3001
                 │ dashboard        │
                 └──────────────────┘
```

n8n triggers the whole pipeline once a day. The backend does the heavy lifting; n8n is purely orchestration so the AI logic stays portable.

---

## Features

- **Multi-source aggregation** — RemoteOK + WeWorkRemotely today, add more in one file
- **AI scoring** — every job rated 1-10 against your profile with a one-sentence rationale
- **Auto cover letters** — generated only for jobs scoring 6+ to save compute
- **Filter by score** — see only top matches (9+) or all decent ones (6+)
- **Local LLM** — runs entirely on your machine, zero API costs
- **Editable profile** — one Python file controls scoring criteria
- **Pluggable AI** — switch between mock, Ollama, or Claude with one env var
- **Daily automation** — n8n schedules the refresh, no cron required

---

## Tech Stack

| Layer | Tech |
| --- | --- |
| Frontend | Next.js 15, Tailwind CSS |
| Backend | FastAPI, SQLAlchemy, SQLite |
| AI | Ollama (qwen2.5:0.5b by default) |
| Sources | RemoteOK JSON API, WeWorkRemotely RSS |
| Automation | n8n |

---

## Setup

### 1. Prerequisites
- Python 3.10+
- Node.js 18+
- [Ollama](https://ollama.com/download) with a small model: `ollama pull qwen2.5:0.5b`
- [n8n](https://docs.n8n.io/hosting/installation/npm/) (optional — for daily auto-runs)

### 2. Install

```bash
git clone https://github.com/<you>/ai-job-hunter.git
cd ai-job-hunter

# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cd ..

# Frontend
cd frontend
npm install
cd ..

cp .env.example .env
```

### 3. Edit your profile
Open `backend/profile.py` and update with your real titles, skills, salary, experience, deal-breakers.

### 4. Run

```bash
# Terminal 1 — backend
cd backend
uvicorn main:app --port 8001

# Terminal 2 — frontend
cd frontend
npm run dev

# Terminal 3 — n8n (optional)
npx n8n
```

Then:
- Dashboard: http://localhost:3001
- API docs: http://localhost:8001/docs
- n8n: http://localhost:5678

### 5. Trigger the first fetch

Either:
- Open n8n, import `n8n/workflow.json`, click **Execute Workflow**, OR
- Hit the API directly: `curl -X POST http://localhost:8001/refresh-jobs`

Wait ~60 seconds for the AI to score and write cover letters, then refresh the dashboard.

---

## The n8n workflow (5 nodes)

| Node | Role |
| --- | --- |
| **Every 24h** | Cron trigger |
| **Fetch + Score + Save** | Calls `/refresh-jobs` — backend does everything |
| **Fetch Stats** | Pulls current counts |
| **Any 9+ matches?** | IF node — routes only if there's something worth notifying about |
| **Notify (placeholder)** | Hook for Email/Telegram/Slack — swap to your preferred channel |

---

## Adding a new job source

Drop a new file in `backend/sources/` that exports `fetch() -> list[dict]`, then register it in `sources/__init__.py`. The normalized schema is:

```python
{
    "source": "your-source",
    "source_id": "your-source-unique-id",  # used for dedup
    "title": "...",
    "company": "...",
    "location": "...",
    "remote": "remote",  # or hybrid / onsite / unknown
    "salary": "...",     # optional
    "url": "...",
    "description": "...",
    "posted_at": datetime,  # optional
}
```

---

## License

MIT — see [LICENSE](LICENSE)
