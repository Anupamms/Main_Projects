import {useEffect, useRef, useState} from "react";
import {useNavigate} from "react-router-dom";
import axios from "axios";

import LoadingStatus from "./LoadingStatus.jsx";
import {API_BASE_URL} from "../util.js";


function ResumeAnalyzer() {
    const navigate = useNavigate();
    const fileInputRef = useRef(null);
    const [file, setFile] = useState(null);
    const [jobId, setJobId] = useState(null);
    const [jobStatus, setJobStatus] = useState(null);
    const [error, setError] = useState(null);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        let pollInterval;

        if (jobId && (jobStatus === "pending" || jobStatus === "processing")) {
            pollInterval = setInterval(() => {
                pollJobStatus(jobId);
            }, 3000);
        }

        return () => {
            if (pollInterval) {
                clearInterval(pollInterval);
            }
        };
    }, [jobId, jobStatus]);

    const handleFileChange = (event) => {
        const selectedFile = event.target.files?.[0];
        setError(null);

        if (!selectedFile) {
            setFile(null);
            return;
        }

        const extension = selectedFile.name.split(".").pop()?.toLowerCase();
        if (!["pdf", "docx"].includes(extension)) {
            setFile(null);
            setError("Please upload a PDF or DOCX resume.");
            return;
        }

        setFile(selectedFile);
    };

    const uploadResume = async (event) => {
        event.preventDefault();

        if (!file) {
            setError("Choose a PDF or DOCX resume before starting analysis.");
            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        setLoading(true);
        setError(null);

        try {
            const response = await axios.post(`${API_BASE_URL}/resume/upload`, formData, {
                headers: {"Content-Type": "multipart/form-data"},
            });
            const {job_id, status} = response.data;
            setJobId(job_id);
            setJobStatus(status);
            pollJobStatus(job_id);
        } catch (err) {
            setError(err.response?.data?.detail || `Failed to upload resume: ${err.message}`);
            setLoading(false);
        }
    };

    const pollJobStatus = async (id) => {
        try {
            const response = await axios.get(`${API_BASE_URL}/jobs/${id}`);
            const {status, error: jobError} = response.data;
            setJobStatus(status);

            if (status === "completed") {
                setLoading(false);
                navigate(`/resume/${id}`);
            } else if (status === "failed" || jobError) {
                setError(jobError || "Resume analysis failed.");
                setLoading(false);
            }
        } catch (err) {
            setError(err.response?.data?.detail || `Failed to check job status: ${err.message}`);
            setLoading(false);
        }
    };

    const reset = () => {
        setFile(null);
        setJobId(null);
        setJobStatus(null);
        setError(null);
        setLoading(false);
        if (fileInputRef.current) {
            fileInputRef.current.value = "";
        }
    };

    if (loading) {
        return <LoadingStatus filename={file?.name} status={jobStatus || "pending"} />;
    }

    return <div className="resume-analyzer">
        {error && <div className="error-message">
            <p>{error}</p>
            <button type="button" onClick={reset}>Try Again</button>
        </div>}

        <form className="upload-panel" onSubmit={uploadResume}>
            <div className="upload-copy">
                <h2>Resume Review</h2>
                <p>Get ATS score, grammar score, strengths, missing skills, improvement suggestions, job roles, and certification recommendations.</p>
            </div>

            <label className="file-drop">
                <span>{file ? file.name : "Choose a PDF or DOCX resume"}</span>
                <input ref={fileInputRef} type="file" accept=".pdf,.docx" onChange={handleFileChange} />
            </label>

            <button className="primary-btn" type="submit" disabled={!file}>
                Analyze Resume
            </button>
        </form>
    </div>;
}

export default ResumeAnalyzer;
