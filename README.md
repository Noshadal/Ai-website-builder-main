# Multi-Agent AI Website Builder

Turn a single prompt (e.g. _"Build a modern Solar Energy company website."_) into a
complete, organized website plan produced by **five coordinated AI agents** powered
by the Groq API.

```
User → Manager Agent → Content → Image Prompts → Design Research → Organizer → Manager → Download
```

## Architecture

| # | Agent | Responsibility |
|---|-------|----------------|
| 1 | **Manager Agent** | The brain. The only agent the user talks to. Breaks the request into sub-tasks, runs every agent, monitors progress, handles failures, collects outputs, and assembles the final package. |
| 2 | **Content Creation Agent** | Generates professional, SEO-friendly, human-sounding copy (hero, about, services, features, benefits, process, testimonials, pricing, FAQ, contact, CTA, footer). |
| 3 | **Image Prompt Agent** | Analyzes the content and writes detailed prompts for AI image generators (hero, about, services, features, icons, illustrations, backgrounds, team, products). |
| 4 | **Design Research Agent** | Collects design inspiration (Dribbble/Behance/Awwwards/Pinterest/Envato) and produces a structured Design Inspiration Report. |
| 5 | **Project Organizer Agent** | Collects every output into one organized project folder and `project.json`, then zips it for download. |

The pipeline is **future-ready**: add a new agent by subclassing `BaseAgent`
and appending it to `backend/agents/registry.py` — no existing code changes.

```
backend/
  main.py                 # FastAPI entrypoint
  requirements.txt
  .env.example
  config/settings.py      # env-based config (Groq key stays server-side)
  models/schemas.py       # Pydantic models
  agents/
    base_agent.py         # BaseAgent + AgentContext (extensibility)
    registry.py           # single place to plug in new agents
    manager_agent.py      # orchestrator
    content_agent.py
    image_prompt_agent.py
    design_research_agent.py
    project_organizer_agent.py
  routes/projects.py      # REST API + background jobs
  services/               # groq, job store, design research
  utils/                  # logging, file/zip helpers

frontend/                 # React + Vite + Tailwind dashboard
  src/
    App.jsx
    components/           # Sidebar, AgentCard, LogsPanel, Workspace, Modal...
    hooks/useJob.js       # live status polling
    api/client.js         # axios client (proxied to backend)
```

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- A **Groq API key** — get one at https://console.groq.com/keys

> **Security:** the Groq API key lives only in `backend/.env` and is used
> server-side. It is **never** sent to or exposed in the frontend.

## 1. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# open .env and set GROQ_API_KEY=...

uvicorn main:app --reload
```

The API runs at http://localhost:8000 (interactive docs at `/docs`).

## 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The Vite dev server proxies `/api` to the backend,
so no extra configuration is needed.

## Using the app

1. Click **New Project**.
2. Enter one prompt describing the website.
3. Watch the five agent cards update in real time (status, progress, logs).
4. When the Manager finishes, click **Download** to get the zipped project:

```
Solar_Website/
  content/website_content.md
  images/image_prompts.md
  design/design_report.md
  design/screenshots/
  reports/summary.md
  project.json
```

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/health` | Health + whether Groq is configured |
| `POST` | `/api/projects` | Start a job `{ "prompt": "..." }` → `{ job_id }` |
| `GET`  | `/api/projects` | List all jobs (history) |
| `GET`  | `/api/projects/{id}` | Live job state (agents, progress, logs) |
| `GET`  | `/api/projects/{id}/download` | Download packaged project (zip) |

## Notes

- Jobs are stored in memory for simplicity. Swap `services/job_store.py` for
  Redis/Postgres in production — the interface is already decoupled.
- The Design Research Agent's web lookup is best-effort; design galleries block
  scraping, so it degrades gracefully to Groq-generated inspiration.
