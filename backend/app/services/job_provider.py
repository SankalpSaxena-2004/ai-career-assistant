import httpx
from typing import Any, Dict, List

from app.config import settings

CURATED_JOBS: List[Dict[str, Any]] = [
    {
        "id": "job-101",
        "title": "Senior AI & Full-Stack Engineer (Python / React / LangGraph)",
        "company": "NebulaAI Labs",
        "location": "San Francisco, CA (Remote)",
        "remote": True,
        "experience_level": "Senior",
        "salary_range": "$165,000 - $205,000",
        "url": "https://example.com/jobs/senior-ai-fullstack",
        "skills": ["Python", "FastAPI", "React", "TypeScript", "LangGraph", "LLM", "Docker", "PostgreSQL"],
        "description": (
            "We are seeking a Senior AI & Full-Stack Engineer to architect multi-agent workflows "
            "using LangGraph, Python, and FastAPI, paired with a modern React and TypeScript dashboard. "
            "Experience with RAG, vector databases, Docker, CI/CD, and automated testing (pytest) is highly valued."
        ),
    },
    {
        "id": "job-102",
        "title": "Backend Python / FastAPI Engineer",
        "company": "FlowScale Systems",
        "location": "New York, NY (Hybrid)",
        "remote": False,
        "experience_level": "Mid",
        "salary_range": "$135,000 - $165,000",
        "url": "https://example.com/jobs/backend-fastapi",
        "skills": ["Python", "FastAPI", "PostgreSQL", "Redis", "Docker", "Kubernetes", "REST API", "AWS"],
        "description": (
            "Join FlowScale Systems to build high-throughput microservices in Python and FastAPI. "
            "You will design REST APIs, optimize PostgreSQL and Redis queries, and deploy containerized workloads on AWS EKS."
        ),
    },
    {
        "id": "job-103",
        "title": "Applied AI Engineer - Agentic Workflows",
        "company": "Vanguard Cortex",
        "location": "Remote (US / Global)",
        "remote": True,
        "experience_level": "Mid",
        "salary_range": "$145,000 - $185,000",
        "url": "https://example.com/jobs/applied-ai-agents",
        "skills": ["Python", "LangGraph", "LangChain", "OpenAI", "RAG", "FastAPI", "System Design", "Pytest"],
        "description": (
            "Design and evaluate multi-agent LLM applications using LangGraph and LangChain. "
            "You will build tool-calling pipelines, prompt evaluation harnesses, and production FastAPI services."
        ),
    },
    {
        "id": "job-104",
        "title": "Frontend React & TypeScript Engineer",
        "company": "PixelCraft Cloud",
        "location": "Austin, TX (Remote)",
        "remote": True,
        "experience_level": "Mid",
        "salary_range": "$125,000 - $155,000",
        "url": "https://example.com/jobs/frontend-react-ts",
        "skills": ["React", "TypeScript", "JavaScript", "Tailwind", "HTML", "CSS", "REST API", "Git"],
        "description": (
            "Build responsive, accessible SaaS dashboards in React, TypeScript, and Tailwind CSS. "
            "Collaborate closely with backend API teams to deliver real-time analytics and smooth user workflows."
        ),
    },
    {
        "id": "job-105",
        "title": "Full-Stack Software Engineer (AI Products)",
        "company": "Horizon Talent Tech",
        "location": "Seattle, WA (Hybrid)",
        "remote": False,
        "experience_level": "Entry",
        "salary_range": "$115,000 - $140,000",
        "url": "https://example.com/jobs/fullstack-ai-products",
        "skills": ["Python", "FastAPI", "React", "SQL", "SQLite", "Docker", "Git", "REST API"],
        "description": (
            "Work across our Python FastAPI backend and React frontend to ship AI-powered career and productivity tools. "
            "Ideal for engineers passionate about clean APIs, intuitive UI, and rapid iteration."
        ),
    },
    {
        "id": "job-106",
        "title": "Machine Learning & MLOps Engineer",
        "company": "Stratos Data",
        "location": "Remote",
        "remote": True,
        "experience_level": "Senior",
        "salary_range": "$160,000 - $195,000",
        "url": "https://example.com/jobs/mlops-engineer",
        "skills": ["Python", "PyTorch", "Docker", "Kubernetes", "AWS", "CI/CD", "Airflow", "FastAPI"],
        "description": (
            "Scale model training and inference pipelines on Kubernetes and AWS. "
            "Strong Python, Docker, CI/CD, and model serving with FastAPI required."
        ),
    },
]


async def search_jobs_external_or_curated(
    query: str,
    location: str = "",
    remote_only: bool = False,
    experience_level: str = "Any",
) -> List[Dict[str, Any]]:
    # Try Adzuna if configured
    if settings.adzuna_app_id and settings.adzuna_app_key:
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(
                    "https://api.adzuna.com/v1/api/jobs/us/search/1",
                    params={
                        "app_id": settings.adzuna_app_id,
                        "app_key": settings.adzuna_app_key,
                        "what": query,
                        "where": location or "remote",
                        "results_per_page": 10,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    results = []
                    for item in data.get("results", []):
                        loc_name = item.get("location", {}).get("display_name", "")
                        is_remote = "remote" in (loc_name + " " + item.get("description", "")).lower()
                        if remote_only and not is_remote:
                            continue
                        results.append(
                            {
                                "id": str(item.get("id", "")),
                                "title": item.get("title", "Software Role"),
                                "company": item.get("company", {}).get("display_name", "Company"),
                                "location": loc_name or "Remote",
                                "remote": is_remote,
                                "experience_level": experience_level if experience_level != "Any" else "Mid",
                                "salary_range": (
                                    f"${int(item['salary_min']):,} - ${int(item['salary_max']):,}"
                                    if item.get("salary_min") and item.get("salary_max")
                                    else "Competitive"
                                ),
                                "url": item.get("redirect_url", ""),
                                "skills": [],
                                "description": item.get("description", ""),
                            }
                        )
                    if results:
                        return results
        except Exception:
            pass

    # Filter curated jobs by query, location, remote_only, and experience_level
    q_tokens = [t.strip().lower() for t in query.split() if len(t.strip()) > 1]
    loc_lower = location.strip().lower()

    scored: List[tuple[int, Dict[str, Any]]] = []
    for job in CURATED_JOBS:
        if remote_only and not job["remote"]:
            continue
        if experience_level and experience_level != "Any" and job["experience_level"].lower() != experience_level.lower():
            continue
        if loc_lower and loc_lower not in job["location"].lower() and not (loc_lower == "remote" and job["remote"]):
            continue

        haystack = (
            f"{job['title']} {job['company']} {job['description']} {' '.join(job['skills'])}"
        ).lower()
        hits = sum(1 for tok in q_tokens if tok in haystack)
        if not q_tokens or hits > 0:
            scored.append((hits, job))

    scored.sort(key=lambda x: x[0], reverse=True)
    if scored:
        return [j for _, j in scored]

    # Fallback: return all jobs matching remote/exp filters so search always yields helpful results
    return [
        j
        for j in CURATED_JOBS
        if (not remote_only or j["remote"])
        and (experience_level == "Any" or j["experience_level"].lower() == experience_level.lower())
    ] or CURATED_JOBS
