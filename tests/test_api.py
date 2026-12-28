import io
from fastapi.testclient import TestClient
from pypdf import PdfWriter
import api
from src.resume_analyzer.analyzer import GapAnalysis

client = TestClient(api.app)


def _make_sample_pdf_bytes() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_rejects_non_pdf() -> None:
    response = client.post(
        "/analyze",
        files={"resume": ("resume.txt", b"not a pdf", "text/plain")},
        data={"job_description": "Python backend intern"},
    )
    assert response.status_code == 400
    assert "PDF" in response.json()["detail"]


def test_analyze_rejects_empty_jd() -> None:
    pdf_bytes = _make_sample_pdf_bytes()
    response = client.post(
        "/analyze",
        files={"resume": ("resume.pdf", pdf_bytes, "application/pdf")},
        data={"job_description": "   "},
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_analyze_success_with_mocked_llm(monkeypatch) -> None:
    expected = GapAnalysis(
        required_skills=["Python", "FastAPI"],
        missing_keywords=["Docker"],
        matching_strengths=["Python"],
        tailoring_suggestions=["Highlight API and CLI architecture in project bullets."],
    )

    def fake_analyze_resume(resume_text: str, job_description: str) -> GapAnalysis:
        assert "Python" in job_description or len(job_description) > 0
        return expected

    monkeypatch.setattr(api, "analyze_resume", fake_analyze_resume)

    # Patch PdfReader inside api so blank test PDF passes text extraction check
    class FakeReader:
        def __init__(self, _stream) -> None:
            self.pages = [type("Page", (), {"extract_text": lambda self: "Thomas Bang Python"})()]

    monkeypatch.setattr(api, "PdfReader", FakeReader)

    pdf_bytes = _make_sample_pdf_bytes()
    response = client.post(
        "/analyze",
        files={"resume": ("resume.pdf", pdf_bytes, "application/pdf")},
        data={"job_description": "Looking for Python, FastAPI, and Docker experience."},
    )

    assert response.status_code == 200
    assert response.json() == expected.model_dump()