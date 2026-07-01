from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, HttpUrl


class ContactInfo(BaseModel):
    """Basic candidate contact details extracted from the resume."""

    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    links: list[str] = Field(default_factory=list)


class WorkExperience(BaseModel):
    """A single work experience entry."""

    company: str | None = None
    role: str | None = None
    duration: str | None = None
    responsibilities: list[str] = Field(default_factory=list)


class Education(BaseModel):
    """A single education entry."""

    degree: str | None = None
    institution: str | None = None
    year: str | None = None


class ResumeData(BaseModel):
    """Structured resume data returned by the LLM."""

    contact_information: ContactInfo = Field(default_factory=ContactInfo)
    professional_summary: str | None = None
    work_experience: list[WorkExperience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    technical_skills: list[str] = Field(default_factory=list)
    soft_skills: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class UploadResponse(BaseModel):
    """Response returned after a resume is uploaded and parsed."""

    document_id: str
    filename: str
    data: ResumeData


class ResumeRecord(UploadResponse):
    """Persisted resume record."""

    raw_text_preview: str


class ErrorResponse(BaseModel):
    """Standard API error shape."""

    detail: str


class HealthResponse(BaseModel):
    """Simple service health response."""

    status: str


class LLMJsonResponse(BaseModel):
    """Loose model used for early JSON validation."""

    parsed: dict[str, Any]
