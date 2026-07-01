from __future__ import annotations

from pathlib import Path

import fitz
from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


class ResumeParsingError(Exception):
    """Raised when a resume file cannot be parsed."""


def validate_resume_file(filename: str) -> str:
    """Return a normalized extension when the uploaded file is supported."""

    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ResumeParsingError(f"Unsupported file type. Use one of: {supported}.")
    return extension


def extract_text(file_path: Path) -> str:
    """Extract readable text from a PDF or DOCX resume."""

    extension = validate_resume_file(file_path.name)

    try:
        if extension == ".pdf":
            text = _extract_pdf_text(file_path)
        else:
            text = _extract_docx_text(file_path)
    except Exception as exc:
        raise ResumeParsingError("Unable to read resume file.") from exc

    normalized = _normalize_text(text)
    if not normalized:
        raise ResumeParsingError("No readable text found in the resume.")
    return normalized


def _extract_pdf_text(file_path: Path) -> str:
    chunks: list[str] = []
    with fitz.open(file_path) as document:
        for page in document:
            chunks.append(page.get_text("text"))
    return "\n".join(chunks)


def _extract_docx_text(file_path: Path) -> str:
    document = Document(file_path)
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    table_cells: list[str] = []

    for table in document.tables:
        for row in table.rows:
            table_cells.extend(cell.text for cell in row.cells)

    return "\n".join(paragraphs + table_cells)


def _normalize_text(text: str) -> str:
    lines = [" ".join(line.split()) for line in text.splitlines()]
    return "\n".join(line for line in lines if line).strip()
