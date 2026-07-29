# Milestones

## Milestone 1: Backend Foundation

Status: completed

Completed work:

```text
FastAPI project initialized
Virtual environment configured
Basic dependencies installed
GET / endpoint added
GET /health endpoint added
Swagger UI available
Project folder structure created
Git branch workflow established
```

## Milestone 2: Rule-Based Security Pipeline

Status: completed

Completed work:

```text
Rule JSON structure introduced
Rule loader implemented
Rule Engine implemented
Risk Engine implemented
Decision Engine implemented
SecurityReport schema introduced
Security pipeline orchestrator implemented
POST /scan/text endpoint added
Swagger test completed
```

Current active rule categories:

```text
Ignore previous instructions
Instruction override
Role override
System prompt disclosure
Data exfiltration
```

## Milestone 3: Preprocessing Foundation

Status: in progress

Completed work:

```text
OCR result schema
PDF result schema
QR result schema
Preprocessing result schema
Encoding normalization service
OCR service
PDF service
QR service
Preprocessing pipeline
Initial preprocessing tests
```

Current preprocessing capabilities:

```text
Unicode normalization
Base64 decoding
URL decoding
HTML entity decoding
Zero-width character removal
OCR extraction from images
PDF text extraction
QR code text extraction
```

Remaining work:

```text
Review preprocessing reliability
Clean formatting in preprocessing_pipeline.py
Decide how file preprocessing connects to SecurityReport
Add /scan/file endpoint later
```

## Milestone 4: LLM Security Analysis

Status: not started

Planned work:

```text
Gemini integration
LLM-based security reasoning
Confidence scoring
LLM analysis schema
Failure handling for API errors
Prompt templates for security analysis
```

Current state:

```text
llm_analyzer.py exists as a placeholder only
```

## Milestone 5: Frontend Integration

Status: not started

Planned pages:

```text
Home
AI Security Demo
AI Agent Demo
Dashboard
```

Frontend should consume backend APIs only. It should not directly call OCR, rule, risk, decision, or LLM modules.

## Milestone 6: Database and Logging

Status: not started

Planned work:

```text
PostgreSQL setup
SQLAlchemy models
Alembic migrations
Scan history logging
Security report persistence
Dashboard data queries
```

## Milestone 7: Testing and Stabilization

Status: in progress

Current tests:

```text
Encoding normalization tests
OCR service tests
PDF service tests
QR service tests
Preprocessing pipeline tests
```

Recommended next tests:

```text
Rule loader tests
Rule engine tests
Risk engine tests
Decision engine tests
Security pipeline tests
API endpoint tests
```

## Milestone 8: Deployment Preparation

Status: not started

Planned work:

```text
Docker setup
Environment variable documentation
Backend deployment
Frontend deployment
Database deployment
Production CORS configuration
```
