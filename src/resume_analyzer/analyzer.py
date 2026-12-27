import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from pypdf import PdfReader

load_dotenv()


class GapAnalysis(BaseModel):
    required_skills: list[str] = Field(description="Skills explicitly required by the job posting")
    missing_keywords: list[str] = Field(description="Important ATS keywords from the JD missing in the resume")
    matching_strengths: list[str] = Field(description="Skills or experiences already well-represented in the resume")
    tailoring_suggestions: list[str] = Field(description="2-3 concrete bullet-point tweaks without inventing experience")


def extract_text_from_pdf(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def analyze_resume(resume_text: str, job_description: str) -> GapAnalysis:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    prompt = f"""
    Compare the following resume against the job description.
    Extract required skills, identify missing ATS keywords, list matching strengths,
    and suggest 2-3 truthful bullet-point improvements.

    RESUME:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=GapAnalysis,
            temperature=0.2,
        ),
    )

    return GapAnalysis.model_validate_json(response.text)