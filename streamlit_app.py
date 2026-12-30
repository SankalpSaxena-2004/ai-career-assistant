import asyncio
import sys
from pathlib import Path

import streamlit as st

# Ensure backend package is importable
BACKEND_DIR = Path(__file__).resolve().parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.agents.career_graph import career_graph  # noqa: E402
from app.models.database import (  # noqa: E402
    create_application,
    delete_application,
    delete_resume,
    get_resume,
    init_db,
    list_agent_runs,
    list_applications,
    list_resumes,
    save_agent_run,
    save_resume,
    update_application,
)
from app.services.llm_client import active_llm_label  # noqa: E402
from app.services.resume_parser import (  # noqa: E402
    extract_text_from_upload,
    parse_resume_structure,
)

SAMPLE_RESUME_TEXT = """Alex Rivera
alex.rivera@example.com | +1-555-019-2834 | github.com/alexrivera | linkedin.com/in/alexrivera

Summary
Senior Full-Stack & AI Engineer with 5+ years of experience building scalable Python, FastAPI, React, and LangGraph applications.

Skills
Python, FastAPI, React, TypeScript, LangGraph, LangChain, PostgreSQL, Docker, AWS, Git, Pytest, CI/CD

Experience
Lead Software Engineer, Acme AI (2022 - Present)
- Architected multi-agent RAG workflows with LangGraph and FastAPI, reducing latency by 42% for 50,000+ users.
- Built responsive React & TypeScript dashboards with 95% automated test coverage.

Software Engineer, CloudPulse (2020 - 2022)
- Developed REST APIs in Python and PostgreSQL serving 10M+ monthly requests.
- Automated CI/CD pipelines with Docker and GitHub Actions, cutting deploy time by 50%.

Education
B.S. in Computer Science
"""

st.set_page_config(
    page_title="CareerPilot AI — Multi-Agent Career Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()


def run_async(coro):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                return pool.submit(asyncio.run, coro).result()
        return loop.run_until_complete(coro)
    except RuntimeError:
        return asyncio.run(coro)


def render_trace(trace):
    if not trace:
        return
    with st.expander("LangGraph Agent Execution Trace", expanded=True):
        for step in trace:
            st.markdown(
                f"- **{step.get('agent')}** (`{step.get('duration_ms', 0)} ms`) — {step.get('summary')}"
            )


# Sidebar
with st.sidebar:
    st.title("🚀 CareerPilot AI")
    st.caption("LangGraph Multi-Agent Career Assistant")
    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Resume & Analysis",
            "AI Job Search",
            "ATS Optimizer",
            "Cover Letter",
            "App Tracker",
            "LangGraph Studio",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.success(f"**Active Engine:** {active_llm_label()}")

    resumes = list_resumes()
    selected_resume_id = None
    if resumes:
        resume_options = {f"{r['filename']} (Score: {r['analysis'].get('overall_score', 0)})": r["id"] for r in resumes}
        chosen_label = st.selectbox("Active Resume", list(resume_options.keys()))
        selected_resume_id = resume_options[chosen_label]
    else:
        st.info("No resume uploaded yet. Upload one or load the sample resume in **Resume & Analysis**.")


# 1. Overview
if page == "Overview":
    st.header("Multi-Agent Career Command Center")
    st.write(
        "Upload your resume, discover AI-matched jobs, optimize for ATS systems, "
        "generate tailored cover letters, and track every application using collaborating LangGraph agents."
    )

    apps = list_applications()
    runs = list_agent_runs(limit=10)
    latest_score = resumes[0]["analysis"].get("overall_score", 0) if resumes else 0
    avg_match = round(sum(a.get("match_score", 0) for a in apps) / len(apps)) if apps else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Latest Resume Score", f"{latest_score}/100")
    c2.metric("Uploaded Resumes", len(resumes))
    c3.metric("Tracked Applications", len(apps))
    c4.metric("Avg. Job Match", f"{avg_match}%")

    st.subheader("Application Pipeline")
    statuses = ["Saved", "Applied", "Interviewing", "Offer", "Rejected"]
    cols = st.columns(len(statuses))
    for col, status_name in zip(cols, statuses):
        count = sum(1 for a in apps if a.get("status") == status_name)
        col.metric(status_name, count)

    if runs:
        st.subheader("Recent LangGraph Runs")
        for r in runs[:5]:
            st.markdown(f"- **{r['workflow_name']}** — {r['input_summary']} (`{len(r['trace'])} agents`)")


# 2. Resume & Analysis
elif page == "Resume & Analysis":
    st.header("Resume Upload & AI Analysis")
    col_up, col_sample = st.columns([3, 1])
    with col_up:
        uploaded = st.file_uploader("Upload Resume (PDF, DOCX, TXT, MD)", type=["pdf", "docx", "txt", "md"])
    with col_sample:
        st.write("")
        st.write("")
        load_sample = st.button("✨ Load Sample Resume", use_container_width=True)

    if uploaded is not None:
        content = uploaded.read()
        raw_text = extract_text_from_upload(uploaded.name, content)
        if len(raw_text.strip()) < 20:
            st.error("Could not extract enough text from the uploaded file.")
        else:
            with st.spinner("Running SupervisorAgent & ResumeAnalyzerAgent..."):
                parsed = parse_resume_structure(raw_text)
                res = run_async(
                    career_graph.ainvoke(
                        {"task_type": "resume_analysis", "resume_text": raw_text, "parsed_resume": parsed}
                    )
                )
                analysis = res.get("resume_analysis", {})
                trace = res.get("trace", [])
                new_id = save_resume(uploaded.name, raw_text, parsed, analysis)
                save_agent_run("Resume Analysis", uploaded.name, trace, analysis)
                st.session_state["last_resume_trace"] = trace
                st.success(f"Analyzed **{uploaded.name}** (Score: {analysis.get('overall_score', 0)}/100)")
                st.rerun()

    if load_sample:
        with st.spinner("Analyzing sample resume..."):
            parsed = parse_resume_structure(SAMPLE_RESUME_TEXT)
            res = run_async(
                career_graph.ainvoke(
                    {"task_type": "resume_analysis", "resume_text": SAMPLE_RESUME_TEXT, "parsed_resume": parsed}
                )
            )
            analysis = res.get("resume_analysis", {})
            trace = res.get("trace", [])
            save_resume("Alex_Rivera_Resume.txt", SAMPLE_RESUME_TEXT, parsed, analysis)
            save_agent_run("Resume Analysis", "Alex_Rivera_Resume.txt", trace, analysis)
            st.session_state["last_resume_trace"] = trace
            st.rerun()

    if selected_resume_id:
        active = get_resume(selected_resume_id)
        if active:
            st.divider()
            c1, c2, c3 = st.columns(3)
            c1.metric("Overall Score", f"{active['analysis'].get('overall_score', 0)}/100")
            c2.metric("Seniority Level", active["analysis"].get("seniority_level", "Mid-Level"))
            c3.metric("Detected Skills", len(active["parsed"].get("skills", [])))

            st.write(active["analysis"].get("summary", ""))
            st.markdown("**Skills:** " + ", ".join(f"`{s}`" for s in active["parsed"].get("skills", [])))

            col_s, col_g = st.columns(2)
            with col_s:
                st.subheader("Key Strengths")
                for item in active["analysis"].get("strengths", []):
                    st.markdown(f"✅ {item}")
            with col_g:
                st.subheader("Improvement Areas")
                for item in active["analysis"].get("improvement_areas", []):
                    st.markdown(f"⚠️ {item}")

            st.markdown(
                "**Recommended Roles:** "
                + ", ".join(active["analysis"].get("recommended_roles", []))
            )
            if st.button("🗑️ Delete This Resume"):
                delete_resume(active["id"])
                st.rerun()

    render_trace(st.session_state.get("last_resume_trace"))


# 3. AI Job Search
elif page == "AI Job Search":
    st.header("AI-Powered Job Search & Matching")
    with st.form("job_search_form"):
        c1, c2, c3, c4 = st.columns([3, 2, 1.5, 1])
        query = c1.text_input("Role or Keywords", value="Python FastAPI LangGraph React")
        location = c2.text_input("Location (optional)", value="")
        exp = c3.selectbox("Experience", ["Any", "Entry", "Mid", "Senior"])
        remote_only = c4.checkbox("Remote only")
        submitted = st.form_submit_button("🔍 Search & Match Jobs", use_container_width=True)

    if submitted:
        resume_data = get_resume(selected_resume_id) if selected_resume_id else None
        with st.spinner("Running JobSearchAgent & JobMatcherAgent..."):
            res = run_async(
                career_graph.ainvoke(
                    {
                        "task_type": "job_search_and_match",
                        "query": query,
                        "location": location,
                        "remote_only": remote_only,
                        "experience_level": exp,
                        "resume_text": resume_data["raw_text"] if resume_data else "",
                        "parsed_resume": resume_data["parsed"] if resume_data else {},
                    }
                )
            )
            jobs = res.get("job_matches") or res.get("jobs") or []
            trace = res.get("trace", [])
            save_agent_run("Job Search & Match", f"{query} ({location or 'Any'})", trace, {"count": len(jobs)})
            st.session_state["search_jobs"] = jobs
            st.session_state["search_trace"] = trace

    for job in st.session_state.get("search_jobs", []):
        with st.container(border=True):
            top_l, top_r = st.columns([4, 1])
            top_l.subheader(f"{job['title']} — {job['company']}")
            top_l.caption(f"{job['location']} • {job.get('salary_range', 'Competitive')}")
            if "match_score" in job:
                top_r.metric("AI Match", f"{job['match_score']}%")
            st.write(job["description"])
            if job.get("match_reasoning"):
                st.info(job["match_reasoning"])
            if st.button(f"📌 Save '{job['title']}' to Tracker", key=f"save_{job['id']}"):
                create_application(
                    {
                        "job_title": job["title"],
                        "company": job["company"],
                        "location": job["location"],
                        "job_url": job.get("url", ""),
                        "salary_range": job.get("salary_range", ""),
                        "status": "Saved",
                        "match_score": job.get("match_score", 0),
                        "job_description": job.get("description", ""),
                    }
                )
                st.toast("Saved to Application Tracker!")

    render_trace(st.session_state.get("search_trace"))


# 4. ATS Optimizer
elif page == "ATS Optimizer":
    st.header("ATS Optimization Engine")
    with st.form("ats_form"):
        job_title = st.text_input("Target Job Title", value="Senior AI & Full-Stack Engineer")
        jd = st.text_area(
            "Target Job Description",
            value="We are looking for a Senior Full-Stack Engineer skilled in Python, FastAPI, React, TypeScript, LangGraph, Docker, PostgreSQL, AWS, and CI/CD.",
            height=150,
        )
        run_ats = st.form_submit_button("⚡ Run ATSOptimizerAgent")

    if run_ats:
        if not selected_resume_id:
            st.warning("Please upload or load a sample resume in **Resume & Analysis** first.")
        else:
            resume = get_resume(selected_resume_id)
            with st.spinner("Running ATSOptimizerAgent..."):
                res = run_async(
                    career_graph.ainvoke(
                        {
                            "task_type": "ats_optimize",
                            "resume_text": resume["raw_text"],
                            "job_title": job_title,
                            "job_description": jd,
                        }
                    )
                )
                report = res.get("ats_report", {})
                trace = res.get("trace", [])
                save_agent_run("ATS Optimization", job_title, trace, report)
                st.session_state["ats_report"] = report
                st.session_state["ats_trace"] = trace

    report = st.session_state.get("ats_report")
    if report:
        st.metric("ATS Compatibility Score", f"{report.get('ats_score', 0)}%")
        c1, c2 = st.columns(2)
        c1.markdown("**Matched Keywords:** " + ", ".join(f"`{k}`" for k in report.get("matched_keywords", [])))
        c2.markdown("**Missing Keywords:** " + (", ".join(f"`{k}`" for k in report.get("missing_keywords", [])) or "None"))

        st.subheader("Formatting Checks")
        for chk in report.get("formatting_checks", []):
            icon = "✅" if chk.get("passed") else "❌"
            st.markdown(f"{icon} **{chk.get('check')}** — {chk.get('tip')}")

        st.subheader("AI-Suggested Bullet Rewrites")
        for b in report.get("bullet_rewrites", []):
            st.info(f"**{b.get('original_focus')}:** {b.get('improved_bullet')}")

    render_trace(st.session_state.get("ats_trace"))


# 5. Cover Letter
elif page == "Cover Letter":
    st.header("AI Cover Letter Generator")
    with st.form("cl_form"):
        c1, c2 = st.columns(2)
        job_title = c1.text_input("Target Role", value="Senior AI & Full-Stack Engineer")
        company = c2.text_input("Company", value="NebulaAI Labs")
        c3, c4 = st.columns(2)
        hiring_manager = c3.text_input("Hiring Manager", value="Hiring Manager")
        tone = c4.selectbox("Tone", ["Professional", "Enthusiastic", "Concise"])
        jd = st.text_area(
            "Job Description",
            value="Architect multi-agent workflows using LangGraph, Python, and FastAPI with a modern React and TypeScript dashboard.",
            height=130,
        )
        gen_cl = st.form_submit_button("✉️ Generate Cover Letter")

    if gen_cl:
        if not selected_resume_id:
            st.warning("Please upload or load a sample resume in **Resume & Analysis** first.")
        else:
            resume = get_resume(selected_resume_id)
            with st.spinner("Running CoverLetterAgent..."):
                res = run_async(
                    career_graph.ainvoke(
                        {
                            "task_type": "cover_letter",
                            "resume_text": resume["raw_text"],
                            "parsed_resume": resume["parsed"],
                            "job_title": job_title,
                            "company": company,
                            "job_description": jd,
                            "tone": tone,
                            "hiring_manager": hiring_manager,
                        }
                    )
                )
                letter = res.get("cover_letter", "")
                trace = res.get("trace", [])
                save_agent_run("Cover Letter Generation", f"{job_title} @ {company}", trace, {"length": len(letter)})
                st.session_state["cover_letter_text"] = letter
                st.session_state["cover_letter_trace"] = trace

    if st.session_state.get("cover_letter_text"):
        edited = st.text_area("Generated Cover Letter", value=st.session_state["cover_letter_text"], height=320)
        st.download_button(
            "⬇️ Download Cover Letter (.txt)",
            data=edited,
            file_name="Cover_Letter.txt",
            mime="text/plain",
        )

    render_trace(st.session_state.get("cover_letter_trace"))


# 6. App Tracker
elif page == "App Tracker":
    st.header("Application Tracker")
    with st.expander("➕ Add New Application"):
        with st.form("add_app_form"):
            c1, c2, c3 = st.columns(3)
            j_title = c1.text_input("Job Title *")
            j_comp = c2.text_input("Company *")
            j_loc = c3.text_input("Location", value="Remote")
            c4, c5 = st.columns(2)
            j_sal = c4.text_input("Salary Range")
            j_status = c5.selectbox("Status", ["Saved", "Applied", "Interviewing", "Offer", "Rejected"])
            if st.form_submit_button("Save Application"):
                if j_title and j_comp:
                    create_application(
                        {
                            "job_title": j_title,
                            "company": j_comp,
                            "location": j_loc,
                            "salary_range": j_sal,
                            "status": j_status,
                        }
                    )
                    st.rerun()

    filter_status = st.selectbox("Filter by Status", ["All", "Saved", "Applied", "Interviewing", "Offer", "Rejected"])
    apps = list_applications(status=filter_status)
    if not apps:
        st.info("No applications in this stage yet.")
    else:
        for app in apps:
            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([3, 1.5, 1.5, 1])
                c1.markdown(f"**{app['job_title']}** at **{app['company']}**")
                c1.caption(f"{app.get('location', '—')} • Match: {app.get('match_score', 0)}%")
                new_st = c2.selectbox(
                    "Status",
                    ["Saved", "Applied", "Interviewing", "Offer", "Rejected"],
                    index=["Saved", "Applied", "Interviewing", "Offer", "Rejected"].index(app["status"]),
                    key=f"st_{app['id']}",
                    label_visibility="collapsed",
                )
                if new_st != app["status"]:
                    update_application(app["id"], {"status": new_st})
                    st.rerun()
                if c4.button("🗑️", key=f"del_{app['id']}"):
                    delete_application(app["id"])
                    st.rerun()


# 7. LangGraph Studio
elif page == "LangGraph Studio":
    st.header("LangGraph Multi-Agent Studio")
    st.markdown(
        "`SupervisorAgent` → `ResumeAnalyzerAgent` → `JobSearchAgent` → `JobMatcherAgent` → `ATSOptimizerAgent` → `CoverLetterAgent`"
    )
    with st.form("full_pipeline_form"):
        c1, c2 = st.columns([3, 1])
        query = c1.text_input("Target Role Query", value="AI Full-Stack Engineer")
        tone = c2.selectbox("Cover Letter Tone", ["Professional", "Enthusiastic", "Concise"])
        run_pipe = st.form_submit_button("▶️ Run Full 6-Agent Pipeline")

    if run_pipe:
        if not selected_resume_id:
            st.warning("Please upload or load a sample resume in **Resume & Analysis** first.")
        else:
            resume = get_resume(selected_resume_id)
            with st.spinner("Executing all 6 LangGraph agents..."):
                search_res = run_async(
                    career_graph.ainvoke(
                        {
                            "task_type": "job_search_and_match",
                            "query": query,
                            "remote_only": True,
                            "resume_text": resume["raw_text"],
                            "parsed_resume": resume["parsed"],
                        }
                    )
                )
                top_job = (search_res.get("job_matches") or [{}])[0]
                full_res = run_async(
                    career_graph.ainvoke(
                        {
                            "task_type": "full_pipeline",
                            "resume_text": resume["raw_text"],
                            "parsed_resume": resume["parsed"],
                            "query": query,
                            "remote_only": True,
                            "job_title": top_job.get("title", query),
                            "company": top_job.get("company", "Target Company"),
                            "job_description": top_job.get("description", ""),
                            "tone": tone,
                        }
                    )
                )
                trace = full_res.get("trace", [])
                save_agent_run("Full Multi-Agent Pipeline", query, trace, {"top_job": top_job.get("title", "")})
                st.session_state["pipe_res"] = full_res

    pipe_res = st.session_state.get("pipe_res")
    if pipe_res:
        c1, c2, c3 = st.columns(3)
        c1.metric("Resume Score", f"{pipe_res.get('resume_analysis', {}).get('overall_score', 0)}/100")
        top_j = (pipe_res.get("job_matches") or [{}])[0]
        c2.metric("Top Match", f"{top_j.get('match_score', 0)}%")
        c3.metric("ATS Score", f"{pipe_res.get('ats_report', {}).get('ats_score', 0)}%")
        render_trace(pipe_res.get("agent_trace"))
