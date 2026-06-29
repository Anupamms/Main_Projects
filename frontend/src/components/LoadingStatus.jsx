function LoadingStatus({filename, status = "processing"}) {
    return <div className="loading-container">
        <h2>Analyzing Resume</h2>

        <div className="loading-animation">
            <div className="spinner"></div>
        </div>

        <p className="loading-info">
            {filename ? `${filename} is ${status}.` : `Your resume analysis is ${status}.`}
        </p>
    </div>
}

export default LoadingStatus;
