import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Cookie, Depends, File, HTTPException, Response, UploadFile
from sqlalchemy.orm import Session

from core.resume_analyzer import ResumeAnalyzer
from core.text_extractor import extract_text_from_file
from db.database import SessionLocal, get_db
from models.job import AnalysisJob
from models.resume import ResumeAnalysis
from schemas.job import AnalysisUploadResponse
from schemas.resume import ResumeAnalysisResponse

router = APIRouter(
    prefix="/resume",
    tags=["resume"],
)

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


def get_session_id(session_id: Optional[str] = Cookie(None)) -> str:
    if not session_id:
        return str(uuid.uuid4())
    return session_id


@router.post("/upload", response_model=AnalysisUploadResponse)
async def upload_resume(
    background_tasks: BackgroundTasks,
    response: Response,
    file: UploadFile = File(...),
    session_id: str = Depends(get_session_id),
    db: Session = Depends(get_db),
):
    extension = Path(file.filename or "").suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX resumes are supported.")

    response.set_cookie(key="session_id", value=session_id, httponly=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    job_id = str(uuid.uuid4())
    stored_filename = f"{job_id}{extension}"
    file_path = UPLOAD_DIR / stored_filename

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded resume is empty.")
    file_path.write_bytes(file_bytes)

    job = AnalysisJob(
        job_id=job_id,
        session_id=session_id,
        filename=file.filename,
        status="pending",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(
        analyze_resume_task,
        job_id=job_id,
        session_id=session_id,
        original_filename=file.filename or stored_filename,
        file_path=str(file_path),
    )

    return job


def analyze_resume_task(job_id: str, session_id: str, original_filename: str, file_path: str) -> None:
    db = SessionLocal()
    path = Path(file_path)

    try:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        if not job:
            return

        try:
            job.status = "processing"
            db.commit()

            resume_text = extract_text_from_file(path)
            analysis = ResumeAnalyzer.analyze_resume(
                db=db,
                job_id=job_id,
                session_id=session_id,
                filename=original_filename,
                resume_text=resume_text,
            )

            job.analysis_id = analysis.id
            job.status = "completed"
            job.completed_at = datetime.now()
            db.commit()
        except Exception as exc:
            job.status = "failed"
            job.completed_at = datetime.now()
            job.error = str(exc)
            db.commit()
    finally:
        db.close()
        path.unlink(missing_ok=True)


@router.get("/{job_id}", response_model=ResumeAnalysisResponse)
def get_resume_analysis(job_id: str, db: Session = Depends(get_db)):
    analysis = db.query(ResumeAnalysis).filter(ResumeAnalysis.job_id == job_id).first()
    if not analysis:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        if job and job.status != "completed":
            raise HTTPException(status_code=409, detail=f"Analysis is {job.status}")
        raise HTTPException(status_code=404, detail="Resume analysis not found")

    return analysis
