# Multimodal Visual Prompt Injection Defense

A backend security middleware for detecting and defending multimodal AI systems against prompt injection attacks hidden in text, images, PDFs, QR codes, and obfuscated content.

---

## Team Members

- Ahmed Shafeel (Team Lead)
- Ashaya A K
- Mohammed Aimaan Afzal
- Sameeksha Uday Shetty

---

## Technology Stack

### Backend
- FastAPI
- Python
- SQLAlchemy
- PostgreSQL

### Frontend
- React
- Vite
- Tailwind CSS

### AI & Security
- EasyOCR
- OpenCV
- Gemini API
- Rule-Based Detection

---

## Current Backend Capabilities

- FastAPI backend with Swagger UI
- Text scan endpoint: `POST /scan/text`
- Rule-based prompt injection detection
- Risk scoring
- Allow/review/block decision engine
- `SecurityReport` response object
- OCR/PDF/QR preprocessing foundation
- Text normalization utilities for Unicode, Base64, URL encoding, HTML entities, and zero-width characters
- Placeholder LLM analysis stage for future Gemini integration

---

## Project Structure

```text
backend/
frontend/
docs/
datasets/
scripts/
```

---

## Backend Architecture

```text
API Route
  ↓
Security Pipeline
  ↓
Text Extraction
  ↓
Text Preprocessing
  ↓
Rule Engine
  ↓
Risk Engine
  ↓
LLM Analyzer Placeholder
  ↓
Decision Engine
  ↓
SecurityReport
```

Preprocessing services for images, PDFs, QR codes, and encoding normalization live separately under:

```text
backend/app/services/preprocessing/
```

Security analysis modules live under:

```text
backend/app/security/
```

---

## Current Status

Project is under active development.

Completed:

- Backend foundation
- Initial text security scan pipeline
- Core rule files
- Initial preprocessing services

In progress:

- File preprocessing integration
- Security report expansion
- LLM/Gemini security analysis
- Frontend dashboard and demo UI
