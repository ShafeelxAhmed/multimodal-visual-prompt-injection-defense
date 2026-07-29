# Meeting Notes

## Current Project Direction

The project is a security middleware for defending multimodal AI systems against prompt injection attacks hidden in text, images, PDFs, QR codes, and encoded or obfuscated content.

The chatbot and AI agent are demo applications. The actual project is the backend middleware.

## Key Architecture Decisions

```text
Rules are stored as JSON files.
Rule Engine, Risk Engine, and Decision Engine remain independent.
Security Pipeline is the main orchestrator.
SecurityReport is the single response object for security analysis.
Preprocessing services are separate from security analysis modules.
LLM analysis is currently a placeholder and will be implemented later.
```

## Current Completed Work

```text
FastAPI backend foundation
Rule loader
Rule Engine
Risk Engine
Decision Engine
SecurityReport schema
Security pipeline
POST /scan/text endpoint
Core prompt injection rule files
OCR/PDF/QR preprocessing foundation
Encoding normalization service
Initial preprocessing tests
```

## Current Branch Workflow

```text
main
  |
  v
develop
  |
  v
feature/*
```

Feature work should be merged into `develop` through pull requests.

The `main` branch should be kept stable and should not receive direct feature work.

## Recent Git Lesson

A feature branch was accidentally merged into `main`. This was corrected by reverting the merge commit on `main`, then merging the feature branch into `develop` correctly.

Future pull requests should check:

```text
base: develop
compare: feature/<branch-name>
```

## Current Open Questions

```text
How should /scan/file return preprocessing metadata inside SecurityReport?
Should SecurityReport get dedicated OCR/PDF/QR fields or keep them under metadata for now?
When should Gemini analysis affect the final decision?
Should risk scoring stay max-severity based or become weighted?
How should scan history be stored in PostgreSQL?
What should the dashboard display first?
```

## Next Recommended Discussion

Before implementing `/scan/file`, agree on the exact contract between:

```text
services/preprocessing/preprocessing_pipeline.py
```

and:

```text
security/security_pipeline.py
```

The clean approach is:

```text
preprocessing returns extracted text and metadata
security pipeline scans extracted text
SecurityReport returns matches, risk, decision, and metadata
```
