import argparse
from pathlib import Path
from src.resume_analyzer.analyzer import analyze_resume, extract_text_from_pdf


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a resume PDF against a job description.")
    parser.add_argument("--resume", required=True, help="Path to resume PDF")
    parser.add_argument("--jd", required=True, help="Path to job description .txt file")
    args = parser.parse_args()

    resume_text = extract_text_from_pdf(args.resume)
    jd_text = Path(args.jd).read_text(encoding="utf-8")

    if not resume_text.strip():
        raise ValueError(f"No text could be extracted from {args.resume}")
    if not jd_text.strip():
        raise ValueError(f"Job description file is empty: {args.jd}")

    result = analyze_resume(resume_text, jd_text)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()