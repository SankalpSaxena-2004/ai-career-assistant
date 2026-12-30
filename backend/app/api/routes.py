from fastapi import APIRouter, File, HTTPException, UploadFile
from typing import Optional

from app.agents.career_graph import career_graph
from app.models.database import (
    create_application,
    delete_application,
    delete_resume,
    get_resume,
    list_agent_runs,
    list_applications,
    list_resumes,
    save_agent_run,
    save_resume,
    update_application,
)
from app.models.schemas import (
    ATSOptimizeRequest,
    ApplicationCreate,
    ApplicationUpdate,
    CoverLetterRequest,
    FullPipelineRequest,
    JobMatchRequest,
    JobSearchRequest,
)
from app.services.llm_client import active_llm_label
from app.services.resume_parser import extract_text_from_upload, parse_resume_structure

router = APIRouter(prefix="/api")


@router.get("/health")
async def health():
    return {"status": "ok", "engine": active_llm_label()}


@router.get("/dashboard/stats")
async def dashboard_stats():
    resumes = list_resumes()
    apps = list_applications()
    runs = list_agent_runs(limit=10)
    by_status = {"Saved": 0, "Applied": 0, "Interviewing": 0, "Offer": 0, "Rejected": 0}
    for app in apps:
        st = app.get("status", "Saved")
        by_status[st] = by_status.get(st, 0) + 1

    avg_match = round(sum(a.get("match_score", 0) for a in apps) / len(apps)) if apps else 0
    latest_resume_score = resumes[0]["analysis"].get("overall_score", 0) if resumes else 0

    return {
        "total_resumes": len(resumes),
        "latest_resume_score": latest_resume_score,
        "total_applications": len(apps),
        "avg_match_score": avg_match,
        "applications_by_status": by_status,
        "recent_agent_runs": runs[:5],
        "engine": active_llm_label(),
    }


@router.post("/resumes/upload")
async def upload_resume(file: UploadFile = File(...)):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    raw_text = extract_text_from_upload(file.filename or "resume.txt", content)
    if len(raw_text.strip()) < 20:
        raise HTTPException(status_code=400, detail="Could not extract enough text from the resume.")

    parsed = parse_resume_structure(raw_text)
    result = await career_graph.ainvoke(
        {
            "task_type": "resume_analysis",
            "resume_text": raw_text,
            "parsed_resume": parsed,
        }
    )

    analysis = result.get("resume_analysis", {})
    trace = result.get("trace", [])
    resume_id = save_resume(file.filename or "resume.txt", raw_text, parsed, analysis)
    save_agent_run("Resume Analysis", file.filename or "resume.txt", trace, analysis)

    saved = get_resume(resume_id)
    return {**saved, "agent_trace": trace}


@router.get("/resumes")
async def get_resumes():
    return list_resumes()


@router.delete("/resumes/{resume_id}")
async def remove_resume(resume_id: int):
    if not delete_resume(resume_id):
        raise HTTPException(status_code=404, detail="Resume not found")
    return {"deleted": True}


@router.post("/jobs/search")
async def search_jobs(req: JobSearchRequest):
    resume_data = get_resume(req.resume_id) if req.resume_id else None
    state = {
        "task_type": "job_search_and_match",
        "query": req.query,
        "location": req.location,
        "remote_only": req.remote_only,
        "experience_level": req.experience_level,
        "resume_text": resume_data["raw_text"] if resume_data else "",
        "parsed_resume": resume_data["parsed"] if resume_data else {},
    }
    result = await career_graph.ainvoke(state)
    jobs = result.get("job_matches") or result.get("jobs") or []
    trace = result.get("trace", [])
    save_agent_run("Job Search & Match", f"{req.query} ({req.location or 'Any'})", trace, {"count": len(jobs)})
    return {"jobs": jobs, "agent_trace": trace}


@router.post("/jobs/match")
async def match_job(req: JobMatchRequest):
    resume = get_resume(req.resume_id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    result = await career_graph.ainvoke(
        {
            "task_type": "job_search_and_match",
            "resume_text": resume["raw_text"],
            "parsed_resume": resume["parsed"],
            "job_title": req.job_title,
            "company": req.company,
            "job_description": req.job_description,
            "jobs": [
                {
                    "id": "custom",
                    "title": req.job_title,
                    "company": req.company,
                    "location": "Flexible",
                    "remote": True,
                    "experience_level": "Any",
                    "salary_range": "N/A",
                    "url": "",
                    "skills": [],
                    "description": req.job_description,
                }
            ],
        }
    )
    matches = result.get("job_matches", [])
    return {"match": matches[0] if matches else None, "agent_trace": result.get("trace", [])}


@router.post("/ats/optimize")
async def optimize_ats(req: ATSOptimizeRequest):
    resume_text = req.resume_text or ""
    if req.resume_id:
        resume = get_resume(req.resume_id)
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        resume_text = resume["raw_text"]
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Provide either resume_id or resume_text.")

    result = await career_graph.ainvoke(
        {
            "task_type": "ats_optimize",
            "resume_text": resume_text,
            "job_title": req.job_title,
            "job_description": req.job_description,
        }
    )
    report = result.get("ats_report", {})
    trace = result.get("trace", [])
    save_agent_run("ATS Optimization", req.job_title, trace, report)
    return {"report": report, "agent_trace": trace}


@router.post("/cover-letter/generate")
async def generate_cover_letter(req: CoverLetterRequest):
    resume_text = req.resume_text or ""
    parsed = {}
    if req.resume_id:
        resume = get_resume(req.resume_id)
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        resume_text = resume["raw_text"]
        parsed = resume["parsed"]
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Provide either resume_id or resume_text.")

    result = await career_graph.ainvoke(
        {
            "task_type": "cover_letter",
            "resume_text": resume_text,
            "parsed_resume": parsed,
            "job_title": req.job_title,
            "company": req.company,
            "job_description": req.job_description,
            "tone": req.tone,
            "hiring_manager": req.hiring_manager,
        }
    )
    letter = result.get("cover_letter", "")
    trace = result.get("trace", [])
    save_agent_run("Cover Letter Generation", f"{req.job_title} @ {req.company}", trace, {"length": len(letter)})
    return {"cover_letter": letter, "agent_trace": trace}


@router.post("/agents/full-pipeline")
async def run_full_pipeline(req: FullPipelineRequest):
    resume = get_resume(req.resume_id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Run search first so we can pass top job to ATS + Cover Letter
    search_res = await career_graph.ainvoke(
        {
            "task_type": "job_search_and_match",
            "query": req.query,
            "location": req.location,
            "remote_only": req.remote_only,
            "resume_text": resume["raw_text"],
            "parsed_resume": resume["parsed"],
        }
    )
    top_job = (search_res.get("job_matches") or [{}])[0]
    full_res = await career_graph.ainvoke(
        {
            "task_type": "full_pipeline",
            "resume_text": resume["raw_text"],
            "parsed_resume": resume["parsed"],
            "query": req.query,
            "location": req.location,
            "remote_only": req.remote_only,
            "job_title": top_job.get("title", req.query),
            "company": top_job.get("company", "Target Company"),
            "job_description": top_job.get("description", ""),
            "tone": req.tone,
        }
    )
    trace = full_res.get("trace", [])
    save_agent_run("Full Multi-Agent Pipeline", req.query, trace, {"top_job": top_job.get("title", "")})
    return {
        "resume_analysis": full_res.get("resume_analysis"),
        "job_matches": full_res.get("job_matches", []),
        "ats_report": full_res.get("ats_report"),
        "cover_letter": full_res.get("cover_letter", ""),
        "agent_trace": trace,
    }


@router.get("/applications")
async def get_applications(status: Optional[str] = None):
    return list_applications(status=status)


@router.post("/applications")
async def add_application(req: ApplicationCreate):
    return create_application(req.model_dump())


@router.patch("/applications/{app_id}")
async def edit_application(app_id: int, req: ApplicationUpdate):
    updated = update_application(app_id, req.model_dump())
    if not updated:
        raise HTTPException(status_code=404, detail="Application not found")
    return updated


@router.delete("/applications/{app_id}")
async def remove_application(app_id: int):
    if not delete_application(app_id):
        raise HTTPException(status_code=404, detail="Application not found")
    return {"deleted": True}


@router.get("/agents/runs")
async def get_agent_runs():
    return list_agent_runs(limit=20)
