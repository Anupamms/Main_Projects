import './App.css'
import {BrowserRouter as Router, Routes, Route} from "react-router-dom"
import ResumeAnalyzer from "./components/ResumeAnalyzer.jsx";
import ResumeResult from "./components/ResumeResult.jsx";

function App() {
  return (
    <Router>
      <div className="app-container">
        <header>
          <h1>AI Resume Analyzer</h1>
          <p>Upload a PDF or DOCX resume and get structured ATS feedback.</p>
        </header>
        <main>
          <Routes>
            <Route path={"/resume/:jobId"} element={<ResumeResult />} />
            <Route path={"/"} element={<ResumeAnalyzer />}/>
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
