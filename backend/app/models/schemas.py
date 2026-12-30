from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class ResumeAnalysisResponse(BaseModel):
    id: int
    filename: str
    raw_text: str
    parsed: Dict[str, Any]
    analysis: Dict[str, Any]
    created_at: str
    agent_trace: List[Dict[str, Any]] = Field(default_factory=list)


class JobSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Target role, skill, or keywords")
    location: str = Field(default="", description="City, country, or Remote")
    remote_only: bool = False
    experience_level: str = "Any"
    resume_id: Optional[int] = None


class JobMatchRequest(BaseModel):
    resume_id: int
    job_title: str
    company: str = ""
    job_description: str


class ATSOptimizeRequest(BaseModel):
    resume_id: Optional[int] = None
    resume_text: Optional[str] = None
    job_title: str = "Target Role"
    job_description: str


class CoverLetterRequest(BaseModel):
    resume_id: Optional[int] = None
    resume_text: Optional[str] = None
    job_title: str
    company: str
    job_description: str
    tone: Literal["Professional", "Enthusiastic", "Concise"] = "Professional"
    hiring_manager: str = "Hiring Manager"


class ApplicationCreate(BaseModel):
    job_title: str
    company: str
    location: str = ""
    job_url: str = ""
    salary_range: str = ""
    status: Literal["Saved", "Applied", "Interviewing", "Offer", "Rejected"] = "Saved"
    match_score: int = 0
    ats_score: int = 0
    notes: str = ""
    job_description: str = ""
    cover_letter: str = ""
    applied_date: str = ""


class ApplicationUpdate(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    job_url: Optional[str] = None
    salary_range: Optional[str] = None
    status: Optional[Literal["Saved", "Applied", "Interviewing", "Offer", "Rejected"]] = None
    match_score: Optional[int] = None
    ats_score: Optional[int] = None
    notes: Optional[str] = None
    job_description: Optional[str] = None
    cover_letter: Optional[str] = None
    applied_date: Optional[str] = None


class FullPipelineRequest(BaseModel):
    resume_id: int
    query: str
    location: str = ""
    remote_only: bool = False
    tone: Literal["Professional", "Enthusiastic", "Concise"] = "Professional"
