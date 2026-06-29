# AI Resume Analyzer

FastAPI backend for uploading resumes, extracting text, analyzing the resume with Groq through LangChain, saving structured analysis in SQLite, and tracking asynchronous analysis jobs.

## Features

- Upload PDF or DOCX resumes
- Create background analysis jobs
- Extract resume text with `pypdf` and `python-docx`
- Analyze resumes with `ChatGroq`
- Return structured JSON with scores, strengths, weaknesses, suggestions, roles, and certifications
- Store analysis results with SQLAlchemy
- Track job status as `pending`, `processing`, `completed`, or `failed`

## Architecture

```text
Resume Upload
Create Analysis Job
Background Task
Extract Resume Text
Groq LLM Analysis
Structured JSON
Save Analysis
Return Analysis
```

## Installation

```bash
cd backend
uv sync
```

If you are not using `uv`, install the dependencies from `pyproject.toml` with your preferred Python package manager.

## Environment Variables

Create or update `.env`:

```env
DATABASE_URL=sqlite:///./database.db
API_PREFIX=/api
DEBUG=True
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
GROQ_API_KEY=your_groq_api_key
```

## Run

```bash
uvicorn main:app --reload
```

The API docs are available at `http://localhost:8000/docs`.

## API Endpoints

### Upload Resume

`POST /api/resume/upload`

Accepts `multipart/form-data` with a `file` field containing a PDF or DOCX resume.

Example response:

```json
{
  "job_id": "4bd2f995-9f1d-4998-aef2-275f5e8f46dc",
  "status": "pending"
}
```

### Get Job Status

`GET /api/jobs/{job_id}`

Example response:

```json
{
  "job_id": "4bd2f995-9f1d-4998-aef2-275f5e8f46dc",
  "status": "completed",
  "filename": "resume.pdf",
  "created_at": "2026-06-29T10:00:00",
  "analysis_id": 1,
  "completed_at": "2026-06-29T10:00:15",
  "error": null
}
```

### Get Resume Analysis

`GET /api/resume/{job_id}`

Example response:

```json
{
  "candidate_name": "Asha Sharma",
  "email": "asha@example.com",
  "phone": "+91 9876543210",
  "experience": ["2 years as Python Developer"],
  "education": ["B.Tech in Computer Science"],
  "skills": ["Python", "FastAPI", "SQL"],
  "projects": ["Resume Analyzer API"],
  "certifications": ["AWS Cloud Practitioner"],
  "overall_score": 82,
  "ats_score": 78,
  "grammar_score": 90,
  "strengths": ["Clear technical skill section"],
  "weaknesses": ["Project impact metrics are limited"],
  "missing_skills": ["Docker", "CI/CD"],
  "suggestions": ["Add measurable project outcomes"],
  "recommended_roles": ["Backend Developer", "Python Developer"],
  "recommended_certifications": ["AWS Developer Associate"],
  "resume_summary": "Backend-focused candidate with practical Python API experience.",
  "id": 1,
  "job_id": "4bd2f995-9f1d-4998-aef2-275f5e8f46dc",
  "session_id": "a4ed7f4c-1d4d-44db-bf98-6735dcb7276f",
  "filename": "resume.pdf",
  "created_at": "2026-06-29T10:00:15"
}
```

If the job is not complete yet, `GET /api/resume/{job_id}` returns `409 Conflict`.

## Folder Structure

```text
backend/
  core/
    config.py
    prompts.py
    resume_analyzer.py
    text_extractor.py
  db/
    database.py
  models/
    job.py
    resume.py
  routers/
    job.py
    resume.py
  schemas/
    job.py
    resume.py
  uploads/
  main.py
```

## Future Improvements

- Add Alembic migrations
- Add authentication for private resume data
- Add resume comparison against a target job description
- Add cloud storage for uploaded files
- Add automated tests for upload, extraction, job status, and analysis responses
