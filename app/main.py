from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.models import ErrorResponse, HealthResponse, ResumeRecord, UploadResponse
from app.services.llm_service import LLMServiceError, extract_resume_data
from app.services.parser import ResumeParsingError, extract_text, validate_resume_file
from app.services.storage import (
    ResumeNotFoundError,
    UPLOAD_DIR,
    ensure_data_dirs,
    get_resume_record,
    save_resume_record,
)
from app.utils.logger import configure_logging


configure_logging()
ensure_data_dirs()

app = FastAPI(
    title="Resume Parser API",
    description="Upload PDF/DOCX resumes and parse structured resume data with Groq.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Return a simple health check response."""

    return HealthResponse(status="ok")


@app.post(
    "/api/upload",
    response_model=UploadResponse,
    responses={
        400: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
    },
)
async def upload_resume(file: UploadFile = File(...)) -> UploadResponse:
    """Accept a PDF/DOCX resume, parse it with Groq, and store the result."""

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must include a filename.",
        )

    try:
        extension = validate_resume_file(file.filename)
    except ResumeParsingError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    document_id = str(uuid.uuid4())
    safe_filename = Path(file.filename).name
    upload_path = UPLOAD_DIR / f"{document_id}{extension}"

    logger.info(f"Received resume upload: document_id={document_id} filename={safe_filename}")

    try:
        with upload_path.open("wb") as destination:
            shutil.copyfileobj(file.file, destination)

        resume_text = extract_text(upload_path)
        parsed_data = extract_resume_data(resume_text)

        record = ResumeRecord(
            document_id=document_id,
            filename=safe_filename,
            data=parsed_data,
            raw_text_preview=resume_text[:1000],
        )
        save_resume_record(record)
    except ResumeParsingError as exc:
        logger.warning(f"Resume parsing failed: document_id={document_id} error={exc}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except LLMServiceError as exc:
        logger.error(f"LLM extraction failed: document_id={document_id} error={exc}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.exception(f"Unexpected upload failure: document_id={document_id}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error while processing resume.",
        ) from exc
    finally:
        await file.close()

    logger.info(f"Resume parsed successfully: document_id={document_id}")
    return UploadResponse(document_id=document_id, filename=safe_filename, data=parsed_data)


@app.get(
    "/api/resume/{document_id}",
    response_model=UploadResponse,
    responses={404: {"model": ErrorResponse}},
)
def read_resume(document_id: str) -> UploadResponse:
    """Retrieve previously parsed resume data."""

    try:
        record = get_resume_record(document_id)
    except ResumeNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return UploadResponse(
        document_id=record.document_id,
        filename=record.filename,
        data=record.data,
    )
