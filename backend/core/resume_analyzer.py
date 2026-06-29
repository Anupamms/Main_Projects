from sqlalchemy.orm import Session

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from core.config import settings
from core.prompts import RESUME_ANALYSIS_PROMPT
from models.resume import ResumeAnalysis
from schemas.resume import ResumeAnalysisLLMResponse


class ResumeAnalyzer:
    @classmethod
    def _get_llm(cls) -> ChatGroq:
        return ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_KEY,
        )

    @classmethod
    def analyze_resume(
        cls,
        db: Session,
        job_id: str,
        session_id: str,
        filename: str,
        resume_text: str,
    ) -> ResumeAnalysis:
        if not resume_text.strip():
            raise ValueError("Could not extract readable text from the uploaded resume.")

        llm = cls._get_llm()
        parser = PydanticOutputParser(pydantic_object=ResumeAnalysisLLMResponse)

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", RESUME_ANALYSIS_PROMPT),
                ("human", "Resume text:\n\n{resume_text}"),
            ]
        ).partial(format_instructions=parser.get_format_instructions())

        raw_response = llm.invoke(prompt.invoke({"resume_text": resume_text}))
        response_text = raw_response.content if hasattr(raw_response, "content") else raw_response
        analysis = parser.parse(response_text)

        analysis_db = ResumeAnalysis(
            job_id=job_id,
            session_id=session_id,
            filename=filename,
            candidate_name=analysis.candidate_name,
            email=analysis.email,
            phone=analysis.phone,
            experience=analysis.experience,
            education=analysis.education,
            skills=analysis.skills,
            projects=analysis.projects,
            certifications=analysis.certifications,
            overall_score=analysis.overall_score,
            ats_score=analysis.ats_score,
            grammar_score=analysis.grammar_score,
            strengths=analysis.strengths,
            weaknesses=analysis.weaknesses,
            missing_skills=analysis.missing_skills,
            suggestions=analysis.suggestions,
            recommended_roles=analysis.recommended_roles,
            recommended_certifications=analysis.recommended_certifications,
            summary=analysis.resume_summary,
        )
        db.add(analysis_db)
        db.commit()
        db.refresh(analysis_db)
        return analysis_db
