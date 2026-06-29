from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class AnalysisJobResponse(BaseModel):
    job_id: str
    status: str
    filename: Optional[str] = None
    created_at: datetime
    analysis_id: Optional[int] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


    class Config:
        from_attributes = True


class AnalysisUploadResponse(BaseModel):
    job_id: str
    status: str

    class Config:
        from_attributes = True
