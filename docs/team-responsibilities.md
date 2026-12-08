# Team Responsibilities

## Ahmed Shafeel

Role:

```text
Backend Lead and Security Architect
```

Responsibilities:

```text
Security pipeline architecture
Rule Engine
Risk Engine
Decision Engine
SecurityReport response structure
Text scan API endpoint
Backend integration boundaries
GitHub branch and PR workflow
Architecture documentation
```

Current owned modules:

```text
backend/app/security/
backend/app/security/rules/
backend/app/api/scan_routes.py
backend/app/schemas/security_report.py
backend/app/schemas/scan_schema.py
```

## Ashaya A K

Role:

```text
OCR and Document Processing Engineer
```

Responsibilities:

```text
OCR extraction
PDF extraction
QR text extraction
Text preprocessing
Unicode and encoding normalization
Preprocessing tests
```

Current owned modules:

```text
backend/app/services/preprocessing/
backend/app/schemas/ocr_result.py
backend/app/schemas/pdf_result.py
backend/app/schemas/preprocessing_result.py
backend/app/schemas/qr_result.py
backend/tests/test_ocr_service.py
backend/tests/test_pdf_service.py
backend/tests/test_qr_service.py
backend/tests/test_encoding_service.py
backend/tests/test_preprocessing_pipeline.py
```

## Sameeksha Uday Shetty

Role:

```text
AI Security Engineer
```

Responsibilities:

```text
Gemini API integration
LLM-assisted prompt injection analysis
Security analysis prompt design
LLM confidence scoring
LLM failure handling
```

Current integration point:

```text
backend/app/security/llm_analyzer.py
```

The current LLM analyzer is only a placeholder. Gemini integration should replace or extend this module later.

## Mohammed Aimaan Afzal

Role:

```text
Frontend and Integration Engineer
```

Responsibilities:

```text
React frontend
Security scan UI
Chat/demo interface
Dashboard views
Backend API integration
Frontend error states and loading states
```

Current frontend location:

```text
frontend/
```

## Team Boundary Rules

Frontend should call backend API endpoints only.

Preprocessing services should extract and normalize text only.

Security modules should analyze already available text and produce security decisions.

LLM analysis should be added behind the `llm_analyzer.py` integration point.

Database logging should consume `SecurityReport` outputs instead of duplicating security logic.
