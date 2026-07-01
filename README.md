# Resume Parser

FastAPI and Streamlit resume parser that extracts structured resume data from PDF/DOCX files using Groq.

## Features

- Upload PDF or DOCX resumes
- Extract text with PyMuPDF and python-docx
- Use Groq LLM extraction for structured JSON
- Validate responses with Pydantic
- Store parsed results locally by document ID
- Retrieve parsed resumes through a REST endpoint
- Display parsed results in a Streamlit web interface

## Project Structure

```text
resume-parser/
├── app/
│   ├── main.py
│   ├── models.py
│   ├── services/
│   │   ├── llm_service.py
│   │   ├── parser.py
│   │   └── storage.py
│   └── utils/
│       └── logger.py
├── data/
│   ├── resumes/
│   └── uploads/
├── ui/
│   └── streamlit_app.py
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

## Run the API

```bash
uvicorn app.main:app --reload
```

Or on Windows PowerShell:

```powershell
.\scripts\start_api.ps1
```

Open the API docs:

```text
http://localhost:8000/docs
```

## Run the Streamlit UI

In another terminal:

```bash
streamlit run ui/streamlit_app.py
```

Or on Windows PowerShell:

```powershell
.\scripts\start_ui.ps1
```

The UI expects the API to be running at `http://localhost:8000`.

## API Endpoints

### Upload a resume

```http
POST /api/upload
```

Form field:

```text
file: PDF or DOCX resume
```

Example response:

```json
{
  "document_id": "6f750672-8b54-4f9e-93fa-50f2abf74843",
  "filename": "resume.pdf",
  "data": {
    "contact_information": {
      "name": "Jane Doe",
      "email": "jane@example.com",
      "phone": "+1 555 123 4567",
      "location": "New York, NY",
      "links": ["https://linkedin.com/in/janedoe"]
    },
    "professional_summary": "Software engineer...",
    "work_experience": [],
    "education": [],
    "technical_skills": [],
    "soft_skills": [],
    "certifications": []
  }
}
```

### Retrieve parsed resume data

```http
GET /api/resume/{document_id}
```

Returns `404` when the document ID does not exist.

## Notes

- API keys are loaded from environment variables and should never be committed.
- Parsed JSON records are stored locally in `data/resumes`.
- Uploaded files are stored locally in `data/uploads`.
- The LLM prompt asks Groq to return strict JSON and the API validates it before returning a response.
