from __future__ import annotations

import json
from pathlib import Path

from app.models import ResumeRecord


DATA_DIR = Path("data")
UPLOAD_DIR = DATA_DIR / "uploads"
RESUME_DIR = DATA_DIR / "resumes"


class ResumeNotFoundError(Exception):
    """Raised when a resume record cannot be found."""


def ensure_data_dirs() -> None:
    """Create data folders required by the application."""

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    RESUME_DIR.mkdir(parents=True, exist_ok=True)


def save_resume_record(record: ResumeRecord) -> None:
    """Persist a parsed resume record as JSON."""

    ensure_data_dirs()
    path = _record_path(record.document_id)
    path.write_text(record.model_dump_json(indent=2), encoding="utf-8")


def get_resume_record(document_id: str) -> ResumeRecord:
    """Load a parsed resume record by document ID."""

    path = _record_path(document_id)
    if not path.exists():
        raise ResumeNotFoundError(f"Resume document '{document_id}' was not found.")

    payload = json.loads(path.read_text(encoding="utf-8"))
    return ResumeRecord.model_validate(payload)


def _record_path(document_id: str) -> Path:
    return RESUME_DIR / f"{document_id}.json"
