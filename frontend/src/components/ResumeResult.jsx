import {useEffect, useState} from "react";
import {useNavigate, useParams} from "react-router-dom";
import axios from "axios";

import LoadingStatus from "./LoadingStatus.jsx";
import {API_BASE_URL} from "../util.js";


function ResumeResult() {
    const {jobId} = useParams();
    const navigate = useNavigate();
    const [analysis, setAnalysis] = useState(null);
    const [jobStatus, setJobStatus] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        loadAnalysis();
    }, [jobId]);

    const loadAnalysis = async () => {
        setLoading(true);
        setError(null);

        try {
            const response = await axios.get(`${API_BASE_URL}/resume/${jobId}`);
            setAnalysis(response.data);
        } catch (err) {
            if (err.response?.status === 409) {
                await loadJobStatus();
                return;
            }
            setError(err.response?.data?.detail || "Failed to load resume analysis.");
        } finally {
            setLoading(false);
        }
    };

    const loadJobStatus = async () => {
        try {
            const response = await axios.get(`${API_BASE_URL}/jobs/${jobId}`);
            setJobStatus(response.data.status);
            setError(`Analysis is ${response.data.status}. Please refresh in a moment.`);
        } catch (err) {
            setError(err.response?.data?.detail || "Failed to load job status.");
        }
    };

    const renderList = (title, items) => {
        if (!items || items.length === 0) {
            return null;
        }

        return <section className="result-section">
            <h3>{title}</h3>
            <ul>
                {items.map((item, index) => <li key={`${title}-${index}`}>{item}</li>)}
            </ul>
        </section>;
    };

    if (loading) {
        return <LoadingStatus status={jobStatus || "loading"} />;
    }

    if (error) {
        return <div className="error-message">
            <p>{error}</p>
            <button type="button" onClick={() => navigate("/")}>Upload Resume</button>
        </div>;
    }

    if (!analysis) {
        return null;
    }

    return <div className="resume-result">
        <div className="result-header">
            <div>
                <h2>{analysis.candidate_name || "Resume Analysis"}</h2>
                <p>{analysis.filename}</p>
            </div>
            <button type="button" onClick={() => navigate("/")}>New Analysis</button>
        </div>

        <div className="score-grid">
            <ScoreCard label="Overall" value={analysis.overall_score} />
            <ScoreCard label="ATS" value={analysis.ats_score} />
            <ScoreCard label="Grammar" value={analysis.grammar_score} />
        </div>

        <section className="summary-panel">
            <h3>Summary</h3>
            <p>{analysis.resume_summary}</p>
            <div className="contact-row">
                {analysis.email && <span>{analysis.email}</span>}
                {analysis.phone && <span>{analysis.phone}</span>}
            </div>
        </section>

        <div className="result-grid">
            {renderList("Skills", analysis.skills)}
            {renderList("Experience", analysis.experience)}
            {renderList("Education", analysis.education)}
            {renderList("Projects", analysis.projects)}
            {renderList("Certifications", analysis.certifications)}
            {renderList("Strengths", analysis.strengths)}
            {renderList("Weaknesses", analysis.weaknesses)}
            {renderList("Missing Skills", analysis.missing_skills)}
            {renderList("Suggestions", analysis.suggestions)}
            {renderList("Recommended Roles", analysis.recommended_roles)}
            {renderList("Recommended Certifications", analysis.recommended_certifications)}
        </div>
    </div>;
}

function ScoreCard({label, value}) {
    return <div className="score-card">
        <span>{label}</span>
        <strong>{value ?? 0}</strong>
    </div>;
}

export default ResumeResult;
