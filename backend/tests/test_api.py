import io
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Ensure backend root is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ["DATABASE_URL"] = "sqlite:///./test_career_assistant.db"
os.environ["LLM_PROVIDER"] = "local"

from app.main import app  # noqa: E402
from app.models.database import init_db  # noqa: E402

SAMPLE_RESUME = """
Alex Rivera
alex.rivera@example.com | +1-555-019-2834 | github.com/alexrivera | linkedin.com/in/alexrivera

Summary
Senior Full-Stack & AI Engineer with 5+ years of experience building scalable Python, FastAPI, React, and LangGraph applications.

Skills
Python, FastAPI, React, TypeScript, LangGraph, LangChain, PostgreSQL, Docker, AWS, Git, Pytest, CI/CD

Experience
Lead Software Engineer, Acme AI (2022 - Present)
- Architected multi-agent RAG workflows with LangGraph and FastAPI, reducing latency by 42% for 50,000+ users.
- Built responsive React & TypeScript dashboards with 95% automated test coverage.

Education
B.S. in Computer Science
"""


@pytest.fixture(scope="module")
def client():
    db_file = Path("test_career_assistant.db")
    if db_file.exists():
        db_file.unlink()
    init_db()
    with TestClient(app) as c:
        yield c
    if db_file.exists():
        db_file.unlink()


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_upload_analyze_search_ats_cover_letter_and_tracker(client):
    # 1. Upload resume
    resp = client.post(
        "/api/resumes/upload",
        files={"file": ("alex_resume.txt", io.BytesIO(SAMPLE_RESUME.encode("utf-8")), "text/plain")},
    )
    assert resp.status_code == 200
    data = resp.json()
    resume_id = data["id"]
    assert data["analysis"]["overall_score"] >= 70
    assert "Python" in data["parsed"]["skills"]
    assert len(data["agent_trace"]) == 2  # SupervisorAgent + ResumeAnalyzerAgent

    # 2. Job search & match
    search_resp = client.post(
        "/api/jobs/search",
        json={"query": "Python FastAPI LangGraph", "remote_only": True, "resume_id": resume_id},
    )
    assert search_resp.status_code == 200
    jobs = search_resp.json()["jobs"]
    assert len(jobs) >= 1
    assert jobs[0]["match_score"] > 50

    # 3. ATS optimization
    top_job = jobs[0]
    ats_resp = client.post(
        "/api/ats/optimize",
        json={
            "resume_id": resume_id,
            "job_title": top_job["title"],
            "job_description": top_job["description"],
        },
    )
    assert ats_resp.status_code == 200
    report = ats_resp.json()["report"]
    assert 0 <= report["ats_score"] <= 100
    assert len(report["formatting_checks"]) >= 3

    # 4. Cover letter generation
    cl_resp = client.post(
        "/api/cover-letter/generate",
        json={
            "resume_id": resume_id,
            "job_title": top_job["title"],
            "company": top_job["company"],
            "job_description": top_job["description"],
            "tone": "Enthusiastic",
        },
    )
    assert cl_resp.status_code == 200
    assert top_job["company"] in cl_resp.json()["cover_letter"]

    # 5. Full LangGraph pipeline
    pipe_resp = client.post(
        "/api/agents/full-pipeline",
        json={"resume_id": resume_id, "query": "AI Engineer", "remote_only": True, "tone": "Professional"},
    )
    assert pipe_resp.status_code == 200
    pipe_data = pipe_resp.json()
    assert len(pipe_data["agent_trace"]) >= 5

    # 6. Application tracker CRUD
    app_resp = client.post(
        "/api/applications",
        json={
            "job_title": top_job["title"],
            "company": top_job["company"],
            "status": "Applied",
            "match_score": top_job["match_score"],
            "ats_score": report["ats_score"],
        },
    )
    assert app_resp.status_code == 200
    app_id = app_resp.json()["id"]

    patch_resp = client.patch(f"/api/applications/{app_id}", json={"status": "Interviewing"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "Interviewing"

    stats_resp = client.get("/api/dashboard/stats")
    assert stats_resp.status_code == 200
    assert stats_resp.json()["total_applications"] >= 1
    assert stats_resp.json()["applications_by_status"]["Interviewing"] >= 1

    del_resp = client.delete(f"/api/applications/{app_id}")
    assert del_resp.status_code == 200
