from __future__ import annotations

import json
import os
import re

from dotenv import load_dotenv
from groq import Groq, GroqError
from pydantic import ValidationError

from app.models import ResumeData


load_dotenv()


DEFAULT_MODEL = "llama-3.3-70b-versatile"
MAX_RESUME_CHARS = 18000


class LLMServiceError(Exception):
    """Raised when Groq extraction fails."""


def extract_resume_data(resume_text: str) -> ResumeData:
    """Use Groq to convert resume text into validated structured data."""

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise LLMServiceError("GROQ_API_KEY is not configured.")

    client = Groq(api_key=api_key)
    model = os.getenv("GROQ_MODEL", DEFAULT_MODEL)
    prompt = _build_prompt(resume_text[:MAX_RESUME_CHARS])

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a resume parsing engine. Return only valid JSON "
                        "matching the requested schema. Do not include markdown."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )
    except GroqError as exc:
        raise LLMServiceError("Groq request failed.") from exc

    content = response.choices[0].message.content if response.choices else None
    if not content:
        raise LLMServiceError("Groq returned an empty response.")

    try:
        return ResumeData.model_validate(_parse_json_response(content))
    except (json.JSONDecodeError, ValidationError, TypeError) as exc:
        raise LLMServiceError("Groq returned data that could not be validated.") from exc


def _build_prompt(resume_text: str) -> str:
    return f"""
Extract resume information from the text below.

Return exactly this JSON object shape:
{{
  "contact_information": {{
    "name": string or null,
    "email": string or null,
    "phone": string or null,
    "location": string or null,
    "links": [string]
  }},
  "professional_summary": string or null,
  "work_experience": [
    {{
      "company": string or null,
      "role": string or null,
      "duration": string or null,
      "responsibilities": [string]
    }}
  ],
  "education": [
    {{
      "degree": string or null,
      "institution": string or null,
      "year": string or null
    }}
  ],
  "technical_skills": [string],
  "soft_skills": [string],
  "certifications": [string]
}}

Use null for unknown scalar values and [] for unknown lists.
Do not invent facts that are not present in the resume.

Resume text:
\"\"\"
{resume_text}
\"\"\"
""".strip()


def _parse_json_response(content: str) -> dict:
    cleaned = content.strip()
    fenced_match = re.search(r"```(?:json)?\s*(.*?)```", cleaned, re.DOTALL)
    if fenced_match:
        cleaned = fenced_match.group(1).strip()

    return json.loads(cleaned)
