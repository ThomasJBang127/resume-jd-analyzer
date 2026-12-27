import io
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pypdf import PdfReader
from src.resume_analyzer.analyzer import GapAnalysis, analyze_resume

app = FastAPI(
    title="AI Resume & JD Analyzer",
    description="Analyzes a PDF resume against a job description using structured Gemini outputs.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=GapAnalysis)
async def analyze(
    resume: UploadFile = File(..., description="Resume PDF file"),
    job_description: str = Form(..., description="Full job description text"),
) -> GapAnalysis:
    if not resume.filename or not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Resume must be a PDF file.")

    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    pdf_bytes = await resume.read()
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        resume_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to read PDF: {exc}") from exc

    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="No text could be extracted from the PDF.")

    return analyze_resume(resume_text, job_description)