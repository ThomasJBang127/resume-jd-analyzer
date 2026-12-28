# AI Resume & Job Description Analyzer

A Python CLI and FastAPI service that extracts text from a PDF resume, compares it against a job description using the Gemini API with structured JSON outputs (`Pydantic`), and returns ATS keyword gaps, matching strengths, and grounded tailoring suggestions.

## Features

- **Structured LLM Outputs:** Enforces a strict `GapAnalysis` Pydantic schema (`required_skills`, `missing_keywords`, `matching_strengths`, `tailoring_suggestions`) so downstream tools always receive valid JSON.
- **Fail-Fast Input Validation:** Rejects non-PDF uploads, corrupted PDFs, unreadable/empty resumes, and blank job descriptions before calling the Gemini API.
- **Dual Interface:** Use it locally from the command line (`cli.py`) or as a REST API (`api.py`) with interactive Swagger documentation at `/docs`.
- **Offline Unit Testing:** Includes a `pytest` suite using `FastAPI TestClient` and mocked LLM responses so tests run fast without consuming API quota.

## Project Structure

```text
resume-jd-analyzer/
├── src/
│   └── resume_analyzer/
│       ├── __init__.py
│       └── analyzer.py      # PDF extraction, GapAnalysis schema, and Gemini API call
├── tests/
│   └── test_api.py          # Pytest endpoint and validation tests (mocked LLM)
├── api.py                   # FastAPI app (GET /health, POST /analyze)
├── cli.py                   # Command-line entrypoint with input validation
├── requirements.txt         # Project dependencies
├── .gitignore               # Ignores .env, *.pdf, .venv, and cache files
└── README.md
```

## Setup

1. **Clone the repository**
   ```powershell
   git clone [https://github.com/ThomasJBang127/resume-jd-analyzer.git](https://github.com/ThomasJBang127/resume-jd-analyzer.git)
   cd resume-jd-analyzer
   ```

2. **Create and activate a virtual environment (Windows PowerShell)**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configure your API key**
   Create a `.env` file in the project root (ignored by Git) and add your Google AI Studio key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

## Usage

### 1. Command Line (`cli.py`)
Place your resume PDF and a plain-text job description (`jd.txt`) in the project folder, then run:
```powershell
python cli.py --resume my_resume.pdf --jd jd.txt
```

### 2. FastAPI Server (`api.py`)
Start the local development server:
```powershell
uvicorn api:app --reload
```
Open **`http://127.0.0.1:8000/docs`** in your browser to interact with the API:
- **`GET /health`** — Confirms the service is running (`{"status": "ok"}`).
- **`POST /analyze`** — Accepts a multipart form upload (`resume` PDF file + `job_description` text) and returns a `GapAnalysis` JSON response.

### 3. Run Tests (`pytest`)
Run the test suite offline (no API key or quota required):
```powershell
python -m pytest -v
```

## Example Output

```json
{
  "required_skills": [
    "Python",
    "Java",
    "Data Structures & Algorithms",
    "Git",
    "Problem Solving"
  ],
  "missing_keywords": [
    "Agile",
    "CI/CD",
    "Cloud Computing",
    "REST API",
    "Unit Testing"
  ],
  "matching_strengths": [
    "Strong foundation in Data Structures & Algorithms",
    "Proficiency in Java and Python"
  ],
  "tailoring_suggestions": [
    "Highlight unit testing practices and API architecture in your project bullets."
  ]
}
```

## Future Improvements

- Add a `--out report.json` flag in `cli.py` for saving batch application analyses.
- Containerize the FastAPI service with a `Dockerfile` for cloud deployment.