# CareerPilot AI — Multi-Agent AI Career Assistant

A modern, full-stack **AI Career Assistant** built with **Python**, **FastAPI**, **LangGraph**, and **React + Tailwind CSS**.  
Collaborating AI agents analyze resumes, search and rank matching jobs, optimize for Applicant Tracking Systems (ATS), generate tailored cover letters, and track your application pipeline.

---

## Architecture & Collaborating LangGraph Agents

The backend orchestrates a `StateGraph` in [`backend/app/agents/career_graph.py`](backend/app/agents/career_graph.py) with 6 specialized nodes:

1. **SupervisorAgent** — Routes requests to the appropriate single-agent or full multi-agent pipeline and records execution traces.
2. **ResumeAnalyzerAgent** — Parses PDF/DOCX/TXT resumes, extracts skills, sections, and quantified impact metrics, and scores overall readiness.
3. **JobSearchAgent** — Searches curated + external job feeds (optional Adzuna API) with role, location, remote, and experience filters.
4. **JobMatcherAgent** — Compares candidate skills and experience against job descriptions to compute match percentages, overlapping skills, and gaps.
5. **ATSOptimizerAgent** — Evaluates ATS keyword coverage, formatting compliance, and generates quantified bullet-point rewrites.
6. **CoverLetterAgent** — Crafts tailored cover letters in `Professional`, `Enthusiastic`, or `Concise` tones.

> **Zero-Config Local Mode + Live LLM Support**: Works out-of-the-box with the built-in deterministic NLP career engine, and seamlessly upgrades to **OpenAI** (`OPENAI_API_KEY`) or **Google Gemini** (`GEMINI_API_KEY`) when configured in `backend/.env`.

---

## Project Structure

```text
ai-career-assistant/
├── backend/
│   ├── app/
│   │   ├── agents/career_graph.py   # LangGraph StateGraph & 6 collaborating agents
│   │   ├── api/routes.py            # FastAPI REST endpoints
│   │   ├── models/database.py       # SQLite persistence (resumes, applications, runs)
│   │   ├── models/schemas.py        # Pydantic request/response models
│   │   ├── services/                # Resume parser, LLM client, job provider
│   │   ├── config.py                # Environment settings
│   │   └── main.py                  # FastAPI app + static frontend mount
│   ├── tests/test_api.py            # End-to-end pytest suite
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/              # Responsive React dashboard tabs
│   │   ├── api.js                   # Backend API client
│   │   └── App.jsx                  # Main dashboard shell
│   ├── package.json
│   └── vite.config.js
├── Dockerfile                       # Multi-stage production container
└── render.yaml                      # Render Blueprint deployment config
```

---

## Local Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 20+ and npm

### 1. Backend Setup
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env   # Optional: add OPENAI_API_KEY or GEMINI_API_KEY
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup (Development Mode)
```bash
cd frontend
npm install
npm run dev
```
Open **http://localhost:5173** in your browser (Vite proxies `/api` requests to FastAPI on port `8000`).

### 3. Production Single-Server Mode
```bash
cd frontend && npm run build
cd ../backend && uvicorn app.main:app --host 0.0.0.0 --port 8000
```
FastAPI automatically serves the built React app at **http://localhost:8000**.

### 4. Run Tests
```bash
cd backend
pytest -v tests/test_api.py
```

---

## Deployment

- **Docker**: `docker build -t careerpilot-ai . && docker run -p 8000:8000 careerpilot-ai`
- **Render**: Connect your GitHub repository and deploy using the included `render.yaml` Blueprint.
