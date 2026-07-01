from __future__ import annotations

import os
from typing import Any

import requests
import streamlit as st


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


st.set_page_config(page_title="Resume Parser", page_icon="RP", layout="wide")

st.title("Resume Parser")
st.caption("Upload a PDF or DOCX resume and extract structured candidate details with Groq.")


def parse_resume(uploaded_file: Any) -> dict[str, Any]:
    """Send a resume file to the FastAPI backend."""

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type or "application/octet-stream",
        )
    }
    response = requests.post(f"{API_BASE_URL}/api/upload", files=files, timeout=120)
    if not response.ok:
        message = response.json().get("detail", response.text)
        raise RuntimeError(message)
    return response.json()


def show_list(items: list[str]) -> None:
    """Render a simple bullet list or a friendly empty state."""

    if not items:
        st.write("Not found")
        return

    for item in items:
        st.markdown(f"- {item}")


def show_results(result: dict[str, Any]) -> None:
    """Render parsed resume information in organized sections."""

    data = result["data"]
    contact = data.get("contact_information", {})

    st.success(f"Parsed resume: {result['filename']}")
    st.code(result["document_id"], language="text")

    st.subheader("Contact Information")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Name", contact.get("name") or "Not found")
    col2.metric("Email", contact.get("email") or "Not found")
    col3.metric("Phone", contact.get("phone") or "Not found")
    col4.metric("Location", contact.get("location") or "Not found")

    links = contact.get("links") or []
    if links:
        st.markdown("**Links**")
        show_list(links)

    st.subheader("Professional Summary")
    st.write(data.get("professional_summary") or "Not found")

    st.subheader("Work Experience")
    experiences = data.get("work_experience") or []
    if not experiences:
        st.write("Not found")
    for index, experience in enumerate(experiences, start=1):
        title = " | ".join(
            value
            for value in [
                experience.get("role"),
                experience.get("company"),
                experience.get("duration"),
            ]
            if value
        )
        with st.expander(title or f"Experience {index}", expanded=index == 1):
            show_list(experience.get("responsibilities") or [])

    st.subheader("Education")
    education = data.get("education") or []
    if not education:
        st.write("Not found")
    for item in education:
        st.markdown(
            f"**{item.get('degree') or 'Degree not found'}**  \n"
            f"{item.get('institution') or 'Institution not found'}  \n"
            f"{item.get('year') or 'Year not found'}"
        )

    skills_col, cert_col = st.columns(2)
    with skills_col:
        st.subheader("Technical Skills")
        show_list(data.get("technical_skills") or [])
        st.subheader("Soft Skills")
        show_list(data.get("soft_skills") or [])

    with cert_col:
        st.subheader("Certifications")
        show_list(data.get("certifications") or [])


uploaded = st.file_uploader("Resume file", type=["pdf", "docx"])

if uploaded:
    if st.button("Extract Resume Data", type="primary"):
        with st.spinner("Extracting resume details..."):
            try:
                parsed = parse_resume(uploaded)
            except Exception as exc:
                st.error(str(exc))
            else:
                st.session_state["last_result"] = parsed

if "last_result" in st.session_state:
    show_results(st.session_state["last_result"])
