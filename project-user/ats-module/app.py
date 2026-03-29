from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import os
import shutil
from dotenv import load_dotenv
from parser.resume_parser import ResumeParser
from analyzer.ats_scorer import ATSScorer

# Load Environment Variables
load_dotenv()

app = FastAPI(title="AI-Powered ATS Analysis API")

# Enable CORS for the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for development, or specify your frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Scorer
scorer = ATSScorer()

# Directory for temporary file storage
UPLOAD_DIR = "temp_uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@app.post("/analyze-resume")
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: Optional[str] = Form(None),
    job_role: Optional[str] = Form(None)
):
    """
    Accepts a resume file (PDF/DOCX), extracts text, performs AI-powered 
    hybrid analysis (Semantic + AI Scorer), and returns a detailed report.
    """
    # 1. Validate file extension
    extension = os.path.splitext(file.filename)[1].lower()
    if extension not in ['.pdf', '.docx']:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported.")

    # 2. Save file temporarily
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 3. Extract text
        parser = ResumeParser()
        text = parser.extract_text(file_path)
        
        # 4. Analyze and Score (Using AI-Powered logic)
        analysis_report = scorer.analyze(text, job_description, job_role)
        
        return analysis_report

    except Exception as e:
        print(f"Server Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # 4. Cleanup temporary file
        if os.path.exists(file_path):
            os.remove(file_path)

@app.get("/")
async def root():
    return {"message": "ATS Resume Analysis API is running. Use /analyze-resume endpoint."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
