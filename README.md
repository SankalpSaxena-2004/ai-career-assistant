# CareerPilot AI — Multi-Agent AI Career Assistant

A modern, full-stack **AI Career Assistant** built with **Python**, **LangGraph**, **Streamlit**, **FastAPI**, and **React + Tailwind CSS**.  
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

> **Zero-Config Local Mode + Live LLM Support**: Works out-of-the-box with the built-in deterministic NLP career engine, and seamlessly upgrades to **OpenAI** (`OPENAI_API_KEY`) or **Google Gemini** (`GEMINI_API_KEY`) when configured in `backend/.env` or Streamlit Secrets.

---

## Local Setup Instructions

### Option A: Run the Streamlit App (Recommended)
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Open **http://localhost:8501** in your browser.

### Option B: Run FastAPI + React Dashboard
1. **Backend**:
   ```bash
   cd backend
   python -m venv .venv
   .venv\Scripts\activate   # Windows (macOS/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```
2. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Open **http://localhost:5173** in your browser.

### Run Automated Tests
```bash
cd backend
pytest -v tests/test_api.py
```

---

## Deploy on Streamlit Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=SankalpSaxena-2004/ai-career-assistant&branch=main&mainModule=streamlit_app.py).
2. Sign in with GitHub and confirm:
   - **Repository**: `SankalpSaxena-2004/ai-career-assistant`
   - **Branch**: `main`
   - **Main file path**: `streamlit_app.py`
3. Click **Deploy!** (Optionally add `OPENAI_API_KEY` or `GEMINI_API_KEY` in *Advanced settings → Secrets*).
