from pathlib import Path

import pytest

from app.services.parser import ResumeParsingError, validate_resume_file


def test_validate_resume_file_accepts_pdf() -> None:
    assert validate_resume_file("candidate.pdf") == ".pdf"


def test_validate_resume_file_accepts_docx() -> None:
    assert validate_resume_file("candidate.docx") == ".docx"


def test_validate_resume_file_rejects_unsupported_extension() -> None:
    with pytest.raises(ResumeParsingError):
        validate_resume_file("candidate.txt")
