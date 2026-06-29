from sqlalchemy import Column, DateTime, Integer, JSON, String, Text
from sqlalchemy.sql import func

from db.database import Base


class ResumeAnalysis(Base):
    __tablename__ = "resume_analyses"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, index=True, unique=True)
    session_id = Column(String, index=True)
    filename = Column(String)
    candidate_name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    experience = Column(JSON, default=list)
    education = Column(JSON, default=list)
    skills = Column(JSON, default=list)
    projects = Column(JSON, default=list)
    certifications = Column(JSON, default=list)
    overall_score = Column(Integer)
    ats_score = Column(Integer)
    grammar_score = Column(Integer)
    strengths = Column(JSON, default=list)
    weaknesses = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    suggestions = Column(JSON, default=list)
    recommended_roles = Column(JSON, default=list)
    recommended_certifications = Column(JSON, default=list)
    summary = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    @property
    def resume_summary(self) -> str:
        return self.summary
