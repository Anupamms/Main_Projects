from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ResumeAnalysisLLMResponse(BaseModel):
    candidate_name: Optional[str] = Field(description="Candidate full name")
    email: Optional[str] = Field(description="Candidate email address")
    phone: Optional[str] = Field(description="Candidate phone number")
    experience: List[str] = Field(default_factory=list, description="Relevant work experience")
    education: List[str] = Field(default_factory=list, description="Education details")
    skills: List[str] = Field(default_factory=list, description="Technical and professional skills")
    projects: List[str] = Field(default_factory=list, description="Projects mentioned in the resume")
    certifications: List[str] = Field(default_factory=list, description="Certifications already listed")
    overall_score: int = Field(ge=0, le=100, description="Overall resume score from 0 to 100")
    ats_score: int = Field(ge=0, le=100, description="ATS compatibility score from 0 to 100")
    grammar_score: int = Field(ge=0, le=100, description="Grammar and writing quality score from 0 to 100")
    strengths: List[str] = Field(default_factory=list, description="Resume strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Resume weaknesses")
    missing_skills: List[str] = Field(default_factory=list, description="Skills missing for stronger applications")
    suggestions: List[str] = Field(default_factory=list, description="Suggested improvements")
    recommended_roles: List[str] = Field(default_factory=list, description="Recommended job roles")
    recommended_certifications: List[str] = Field(default_factory=list, description="Recommended certifications")
    resume_summary: str = Field(description="Concise professional summary of the resume")


class ResumeAnalysisResponse(ResumeAnalysisLLMResponse):
    id: int
    job_id: str
    session_id: Optional[str] = None
    filename: str
    created_at: datetime

    class Config:
        from_attributes = True
