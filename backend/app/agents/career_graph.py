import json
import re
import time
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, StateGraph

from app.services.job_provider import search_jobs_external_or_curated
from app.services.llm_client import active_llm_label, get_active_llm
from app.services.resume_parser import COMMON_SKILLS, parse_resume_structure


class CareerState(TypedDict, total=False):
    task_type: str
    resume_text: str
    parsed_resume: Dict[str, Any]
    query: str
    location: str
    remote_only: bool
    experience_level: str
    job_title: str
    company: str
    job_description: str
    tone: str
    hiring_manager: str
    jobs: List[Dict[str, Any]]
    resume_analysis: Dict[str, Any]
    job_matches: List[Dict[str, Any]]
    ats_report: Dict[str, Any]
    cover_letter: str
    trace: List[Dict[str, Any]]


def _append_trace(state: CareerState, agent: str, summary: str, start_ts: float) -> List[Dict[str, Any]]:
    trace = list(state.get("trace") or [])
    trace.append(
        {
            "agent": agent,
            "status": "completed",
            "summary": summary,
            "duration_ms": round((time.perf_counter() - start_ts) * 1000, 1),
            "engine": active_llm_label(),
        }
    )
    return trace


def _extract_jd_skills(text: str) -> List[str]:
    lower = text.lower()
    found = []
    for skill in COMMON_SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, lower):
            found.append(skill.title() if len(skill) > 3 else skill.upper())
    return sorted(set(found))


def _try_llm_json(prompt: str) -> Optional[Dict[str, Any]]:
    llm = get_active_llm()
    if not llm:
        return None
    try:
        resp = llm.invoke(prompt)
        content = resp.content if hasattr(resp, "content") else str(resp)
        match = re.search(r"\{.*\}", content, re.S)
        if match:
            return json.loads(match.group(0))
    except Exception:
        return None
    return None


def _try_llm_text(prompt: str) -> Optional[str]:
    llm = get_active_llm()
    if not llm:
        return None
    try:
        resp = llm.invoke(prompt)
        content = resp.content if hasattr(resp, "content") else str(resp)
        return content.strip()
    except Exception:
        return None


def supervisor_node(state: CareerState) -> CareerState:
    t0 = time.perf_counter()
    task = state.get("task_type", "resume_analysis")
    return {
        "trace": _append_trace(
            state,
            "SupervisorAgent",
            f"Initialized LangGraph workflow for task '{task}'.",
            t0,
        )
    }


def resume_analyzer_node(state: CareerState) -> CareerState:
    t0 = time.perf_counter()
    raw_text = state.get("resume_text", "")
    parsed = state.get("parsed_resume") or parse_resume_structure(raw_text)

    llm_data = _try_llm_json(
        "You are an expert technical career coach. Analyze this resume and return ONLY valid JSON with keys: "
        "overall_score (int 0-100), seniority_level (str), summary (str), strengths (list[str]), "
        "improvement_areas (list[str]), recommended_roles (list[str]).\n\nResume:\n"
        + raw_text[:4000]
    )

    if llm_data and isinstance(llm_data.get("overall_score"), (int, float)):
        analysis = {
            "overall_score": int(llm_data["overall_score"]),
            "seniority_level": llm_data.get("seniority_level", "Mid-Level"),
            "summary": llm_data.get("summary", ""),
            "strengths": llm_data.get("strengths", []),
            "improvement_areas": llm_data.get("improvement_areas", []),
            "recommended_roles": llm_data.get("recommended_roles", []),
        }
    else:
        skills = parsed.get("skills", [])
        sections = parsed.get("sections_detected", [])
        quant = parsed.get("quantified_achievements_count", 0)
        years = parsed.get("estimated_years_experience", 0)

        score = 55
        score += min(len(skills) * 2, 20)
        score += min(len(sections) * 3, 12)
        score += min(quant * 4, 13)
        score = min(score, 98)

        seniority = "Senior" if years >= 5 else ("Mid-Level" if years >= 2 else "Entry / Early Career")
        strengths = []
        if len(skills) >= 5:
            strengths.append(f"Strong technical breadth across {len(skills)} detected skills ({', '.join(skills[:5])}).")
        if quant >= 2:
            strengths.append(f"Includes {quant} quantified impact metrics, boosting recruiter credibility.")
        if len(sections) >= 4:
            strengths.append("Well-structured resume with clear standard sections.")
        if not strengths:
            strengths.append("Clear baseline profile ready for targeted keyword optimization.")

        gaps = []
        if quant < 3:
            gaps.append("Add more quantified outcomes (e.g., '% latency reduction', '$ revenue impact', 'users served').")
        if not parsed.get("github") and not parsed.get("linkedin"):
            gaps.append("Include clickable LinkedIn and GitHub/portfolio links in the header.")
        if "Summary" not in sections:
            gaps.append("Add a concise 2-3 line Professional Summary tailored to your target role.")
        if len(skills) < 6:
            gaps.append("Expand the Skills section with core frameworks, cloud, and testing tools.")

        roles = []
        lower_skills = {s.lower() for s in skills}
        if {"python", "fastapi", "langgraph"} & lower_skills:
            roles.append("AI / LangGraph Engineer")
        if {"react", "typescript", "javascript"} & lower_skills:
            roles.append("Full-Stack Software Engineer")
        if {"python", "docker", "aws", "kubernetes"} & lower_skills:
            roles.append("Backend / Cloud Platform Engineer")
        if not roles:
            roles = ["Software Engineer", "Full-Stack Developer", "AI Application Engineer"]

        analysis = {
            "overall_score": score,
            "seniority_level": seniority,
            "summary": (
                f"{seniority} candidate profile with {len(skills)} core technical skills and "
                f"{quant} quantified achievement indicators."
            ),
            "strengths": strengths,
            "improvement_areas": gaps,
            "recommended_roles": roles,
        }

    return {
        "parsed_resume": parsed,
        "resume_analysis": analysis,
        "trace": _append_trace(
            state,
            "ResumeAnalyzerAgent",
            f"Scored resume at {analysis['overall_score']}/100 ({analysis['seniority_level']}) with {len(parsed.get('skills', []))} skills.",
            t0,
        ),
    }


async def job_search_node(state: CareerState) -> CareerState:
    t0 = time.perf_counter()
    jobs = await search_jobs_external_or_curated(
        query=state.get("query", "Software Engineer"),
        location=state.get("location", ""),
        remote_only=bool(state.get("remote_only", False)),
        experience_level=state.get("experience_level", "Any"),
    )
    for job in jobs:
        if not job.get("skills"):
            job["skills"] = _extract_jd_skills(f"{job.get('title', '')} {job.get('description', '')}")

    return {
        "jobs": jobs,
        "trace": _append_trace(
            state,
            "JobSearchAgent",
            f"Retrieved {len(jobs)} relevant job opportunities for '{state.get('query', '')}'.",
            t0,
        ),
    }


def job_matcher_node(state: CareerState) -> CareerState:
    t0 = time.perf_counter()
    parsed = state.get("parsed_resume") or {}
    resume_skills = {s.lower() for s in parsed.get("skills", [])}
    resume_words = set(re.findall(r"[a-z]{3,}", (state.get("resume_text") or "").lower()))

    jobs = state.get("jobs") or []
    if not jobs and state.get("job_description"):
        jobs = [
            {
                "id": "custom-jd",
                "title": state.get("job_title", "Target Role"),
                "company": state.get("company", "Target Company"),
                "location": state.get("location", "Flexible"),
                "remote": True,
                "experience_level": "Any",
                "salary_range": "N/A",
                "url": "",
                "skills": _extract_jd_skills(state.get("job_description", "")),
                "description": state.get("job_description", ""),
            }
        ]

    matched: List[Dict[str, Any]] = []
    for job in jobs:
        job_skills = job.get("skills") or _extract_jd_skills(job.get("description", ""))
        job_skill_set = {s.lower() for s in job_skills}
        overlap = sorted([s for s in job_skills if s.lower() in resume_skills])
        missing = sorted([s for s in job_skills if s.lower() not in resume_skills])

        if job_skill_set:
            skill_ratio = len(overlap) / len(job_skill_set)
        else:
            skill_ratio = 0.5

        jd_words = set(re.findall(r"[a-z]{4,}", job.get("description", "").lower()))
        kw_ratio = (len(resume_words & jd_words) / max(len(jd_words), 1)) if jd_words else 0.3
        score = int(min(98, max(35, round(skill_ratio * 72 + min(kw_ratio * 1.8, 1.0) * 28))))

        reason = (
            f"Matches {len(overlap)}/{max(len(job_skills), 1)} core skills"
            + (f" ({', '.join(overlap[:4])})" if overlap else "")
            + (f"; consider highlighting {', '.join(missing[:3])}." if missing else "; strong full-stack alignment.")
        )

        matched.append(
            {
                **job,
                "match_score": score,
                "matching_skills": overlap,
                "missing_skills": missing,
                "match_reasoning": reason,
            }
        )

    matched.sort(key=lambda j: j["match_score"], reverse=True)
    top_score = matched[0]["match_score"] if matched else 0
    return {
        "job_matches": matched,
        "trace": _append_trace(
            state,
            "JobMatcherAgent",
            f"Ranked {len(matched)} jobs against candidate profile (top match: {top_score}%).",
            t0,
        ),
    }


def ats_optimizer_node(state: CareerState) -> CareerState:
    t0 = time.perf_counter()
    resume_text = state.get("resume_text", "")
    jd = state.get("job_description", "")
    job_title = state.get("job_title", "Target Role")

    llm_data = _try_llm_json(
        "You are an ATS (Applicant Tracking System) optimization expert. Compare the resume and job description. "
        "Return ONLY valid JSON with keys: ats_score (int 0-100), matched_keywords (list[str]), "
        "missing_keywords (list[str]), formatting_checks (list[dict(check, passed, tip)]), "
        "bullet_rewrites (list[dict(original_focus, improved_bullet)]).\n\n"
        f"Job Title: {job_title}\nJob Description:\n{jd[:2500]}\n\nResume:\n{resume_text[:3000]}"
    )

    if llm_data and isinstance(llm_data.get("ats_score"), (int, float)):
        report = llm_data
    else:
        resume_skills = {s.lower() for s in _extract_jd_skills(resume_text)}
        jd_skills = _extract_jd_skills(jd)
        matched_kw = [s for s in jd_skills if s.lower() in resume_skills]
        missing_kw = [s for s in jd_skills if s.lower() not in resume_skills]

        resume_tokens = set(re.findall(r"[a-z]{4,}", resume_text.lower()))
        jd_tokens = set(re.findall(r"[a-z]{4,}", jd.lower()))
        common_terms = sorted(list(resume_tokens & jd_tokens))[:10]

        kw_coverage = len(matched_kw) / max(len(jd_skills), 1) if jd_skills else 0.65
        text_overlap = len(resume_tokens & jd_tokens) / max(len(jd_tokens), 1) if jd_tokens else 0.3
        ats_score = int(min(97, max(40, round(kw_coverage * 65 + min(text_overlap * 2.0, 1.0) * 35))))

        parsed = parse_resume_structure(resume_text)
        formatting_checks = [
            {
                "check": "Contact information present",
                "passed": bool(parsed["email"]),
                "tip": "Email detected." if parsed["email"] else "Add a professional email address at the top.",
            },
            {
                "check": "Standard ATS section headers",
                "passed": len(parsed["sections_detected"]) >= 3,
                "tip": (
                    f"Detected: {', '.join(parsed['sections_detected'])}"
                    if parsed["sections_detected"]
                    else "Use standard headings: Summary, Experience, Skills, Education."
                ),
            },
            {
                "check": "Quantified impact metrics",
                "passed": parsed["quantified_achievements_count"] >= 2,
                "tip": f"Found {parsed['quantified_achievements_count']} quantified metrics (aim for 3+).",
            },
            {
                "check": "Optimal resume length (250-900 words)",
                "passed": 200 <= parsed["word_count"] <= 950,
                "tip": f"Current word count: {parsed['word_count']} words.",
            },
        ]

        focus_kw = ", ".join(missing_kw[:3]) if missing_kw else (matched_kw[0] if matched_kw else job_title)
        bullet_rewrites = [
            {
                "original_focus": "Role alignment & impact",
                "improved_bullet": (
                    f"Architected and shipped production {job_title} features using {focus_kw}, "
                    "reducing API latency by 35% and improving deployment reliability."
                ),
            },
            {
                "original_focus": "Cross-functional & testing",
                "improved_bullet": (
                    "Collaborated with product and engineering teams to deliver automated test coverage (90%+) "
                    "and CI/CD pipelines, cutting release cycle time by 40%."
                ),
            },
        ]

        report = {
            "ats_score": ats_score,
            "matched_keywords": matched_kw or common_terms,
            "missing_keywords": missing_kw,
            "formatting_checks": formatting_checks,
            "bullet_rewrites": bullet_rewrites,
        }

    return {
        "ats_report": report,
        "trace": _append_trace(
            state,
            "ATSOptimizerAgent",
            f"Computed ATS compatibility score {report['ats_score']}% with {len(report.get('missing_keywords', []))} missing keywords.",
            t0,
        ),
    }


def cover_letter_node(state: CareerState) -> CareerState:
    t0 = time.perf_counter()
    resume_text = state.get("resume_text", "")
    parsed = state.get("parsed_resume") or parse_resume_structure(resume_text)
    job_title = state.get("job_title", "Software Engineer")
    company = state.get("company", "your team")
    jd = state.get("job_description", "")
    tone = state.get("tone", "Professional")
    hiring_manager = state.get("hiring_manager", "Hiring Manager")

    llm_letter = _try_llm_text(
        f"Write a tailored, compelling cover letter in a {tone} tone.\n"
        f"Candidate Name: {parsed.get('name', 'Candidate')}\n"
        f"Target Role: {job_title} at {company}\n"
        f"Hiring Manager: {hiring_manager}\n"
        f"Job Description:\n{jd[:2000]}\n\n"
        f"Candidate Resume:\n{resume_text[:2500]}\n\n"
        "Keep it concise (3-4 paragraphs), specific to the role, and ready to send."
    )

    if llm_letter:
        letter = llm_letter
    else:
        skills = parsed.get("skills", [])
        jd_skills = _extract_jd_skills(jd)
        highlight_skills = [s for s in jd_skills if s in skills] or skills[:5] or ["Python", "FastAPI", "React"]
        skill_str = ", ".join(highlight_skills[:5])

        if tone == "Enthusiastic":
            opener = (
                f"I am thrilled to apply for the {job_title} position at {company}! "
                f"Your mission and technical challenges align directly with my passion for building high-impact software."
            )
        elif tone == "Concise":
            opener = (
                f"I am writing to express my interest in the {job_title} role at {company}. "
                f"With hands-on expertise in {skill_str}, I can contribute immediately to your engineering goals."
            )
        else:
            opener = (
                f"I am writing to apply for the {job_title} position at {company}. "
                f"With a strong foundation in {skill_str}, I bring proven experience delivering scalable, production-grade systems."
            )

        letter = (
            f"Dear {hiring_manager},\n\n"
            f"{opener}\n\n"
            f"In my recent work, I have designed and shipped end-to-end solutions spanning {skill_str}. "
            f"I focus on clean architecture, measurable performance improvements, and reliable automated testing—skills "
            f"that directly address the requirements outlined for {company}'s {job_title} role.\n\n"
            f"I would welcome the opportunity to discuss how my background and collaborative mindset can help {company} "
            f"accelerate its roadmap. Thank you for your time and consideration.\n\n"
            f"Sincerely,\n{parsed.get('name', 'Candidate')}\n"
            + (f"{parsed.get('email', '')}" if parsed.get("email") else "")
        ).strip()

    return {
        "cover_letter": letter,
        "trace": _append_trace(
            state,
            "CoverLetterAgent",
            f"Generated {tone.lower()} cover letter tailored for {job_title} at {company}.",
            t0,
        ),
    }


def _route_after_supervisor(state: CareerState) -> str:
    task = state.get("task_type", "resume_analysis")
    if task == "resume_analysis":
        return "resume_analyzer_node"
    if task == "job_search_and_match":
        return "job_search_node"
    if task == "ats_optimize":
        return "ats_optimizer_node"
    if task == "cover_letter":
        return "cover_letter_node"
    if task == "full_pipeline":
        return "resume_analyzer_node"
    return "resume_analyzer_node"


def _route_after_resume_analyzer(state: CareerState) -> str:
    if state.get("task_type") == "full_pipeline":
        return "job_search_node"
    return END


def _route_after_job_search(state: CareerState) -> str:
    if state.get("parsed_resume") or state.get("resume_text"):
        return "job_matcher_node"
    return END


def _route_after_job_matcher(state: CareerState) -> str:
    if state.get("task_type") == "full_pipeline" and state.get("job_matches"):
        return "ats_optimizer_node"
    return END


def _route_after_ats(state: CareerState) -> str:
    if state.get("task_type") == "full_pipeline":
        return "cover_letter_node"
    return END


def build_career_graph():
    workflow = StateGraph(CareerState)

    workflow.add_node("supervisor_node", supervisor_node)
    workflow.add_node("resume_analyzer_node", resume_analyzer_node)
    workflow.add_node("job_search_node", job_search_node)
    workflow.add_node("job_matcher_node", job_matcher_node)
    workflow.add_node("ats_optimizer_node", ats_optimizer_node)
    workflow.add_node("cover_letter_node", cover_letter_node)

    workflow.set_entry_point("supervisor_node")

    workflow.add_conditional_edges(
        "supervisor_node",
        _route_after_supervisor,
        {
            "resume_analyzer_node": "resume_analyzer_node",
            "job_search_node": "job_search_node",
            "ats_optimizer_node": "ats_optimizer_node",
            "cover_letter_node": "cover_letter_node",
        },
    )
    workflow.add_conditional_edges(
        "resume_analyzer_node",
        _route_after_resume_analyzer,
        {"job_search_node": "job_search_node", END: END},
    )
    workflow.add_conditional_edges(
        "job_search_node",
        _route_after_job_search,
        {"job_matcher_node": "job_matcher_node", END: END},
    )
    workflow.add_conditional_edges(
        "job_matcher_node",
        _route_after_job_matcher,
        {"ats_optimizer_node": "ats_optimizer_node", END: END},
    )
    workflow.add_conditional_edges(
        "ats_optimizer_node",
        _route_after_ats,
        {"cover_letter_node": "cover_letter_node", END: END},
    )
    workflow.add_edge("cover_letter_node", END)

    return workflow.compile()


career_graph = build_career_graph()
