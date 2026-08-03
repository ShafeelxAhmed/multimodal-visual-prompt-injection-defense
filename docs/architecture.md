# Architecture

## Project Goal

Multimodal Visual Prompt Injection Defense is a backend security middleware for scanning text extracted from multimodal inputs before that content reaches an AI model.

The chatbot, dashboard, and future agent demos are consumers of this middleware. The core project is the security pipeline.

## Current Backend Flow

```text
Client
  |
  v
FastAPI endpoint
  |
  v
Security Pipeline
  |
  +--> Text Extraction stage
  |
  +--> Text Preprocessing stage
  |
  +--> Rule Engine
  |
  +--> Risk Engine
  |
  +--> LLM Security Judge (pre-decision analysis)
  |
  +--> Decision Engine
  |
  v
SecurityReport
```

## Security Layers

There are two separate AI security layers. They are not the same component:

1. **LLM Security Judge** (pre-decision analysis)

   Location: `backend/app/security/llm_analyzer.py`

   A security classifier that asks Gemini whether the processed text is
   malicious before the final decision is made. Its result is reported in
   `SecurityReport.metadata["llm_analysis"]`. The LLM judge result does
   not currently change the final allow/review/block decision, which is
   still driven by the Rule Engine and Risk Engine.

2. **Chat secure prompting** (post-decision final-response protection)

   Location: `backend/app/api/chat.py`, `backend/app/services/secure_llm_service.py`

   A final AI response layer that wraps OCR text safely before asking
   Gemini to answer the user. It protects the final response, it does
   not scan or judge inputs.

These are separate layers and should stay independent.

## Current Text Scan Flow

```text
POST /scan/text
  |
  v
scan_routes.py
  |
  v
security_pipeline.py
  |
  v
text_extractor.py
  |
  v
text_preprocessor.py
  |
  v
rule_engine.py
  |
  v
risk_engine.py
  |
  v
llm_analyzer.py (LLM Security Judge)
  |
  v
decision_engine.py
  |
  v
SecurityReport
```

## Module Responsibilities

### API Layer

Location:

```text
backend/app/api/
```

Responsible for exposing FastAPI routes.

Current route module:

```text
scan_routes.py
```

Current endpoint:

```text
POST /scan/text
```

The API layer should stay thin. It should validate requests, call the pipeline, and return the response.

### Schema Layer

Location:

```text
backend/app/schemas/
```

Responsible for Pydantic request and response models.

Current security schemas:

```text
scan_schema.py
security_report.py
llm_analysis.py
```

Current preprocessing schemas:

```text
ocr_result.py
pdf_result.py
preprocessing_result.py
qr_result.py
```

### Security Layer

Location:

```text
backend/app/security/
```

Responsible for security analysis and final security decisions.

Current modules:

```text
rule_engine.py
risk_engine.py
decision_engine.py
security_pipeline.py
text_extractor.py
text_preprocessor.py
llm_analyzer.py (LLM Security Judge)
rules/
```

The LLM Security Judge in `llm_analyzer.py` is a security classifier.
It sends processed text to Gemini and asks whether the text is
malicious. It never follows instructions inside the analyzed text. It
handles missing config, API errors, and unparseable responses by
returning a structured error result so the rest of the pipeline keeps
running.

### Preprocessing Services

Location:

```text
backend/app/services/preprocessing/
```

Responsible for extracting and normalizing text from files before security analysis.

Current modules:

```text
encoding_service.py
file_detector.py
ocr_service.py
pdf_service.py
preprocessing_pipeline.py
qr_service.py
```

Current preprocessing capabilities include Unicode normalization, Base64 decoding, URL decoding, HTML entity decoding, zero-width character removal, OCR extraction, PDF extraction, and QR text extraction.

## Boundary Rules

Preprocessing services are responsible only for extracting and normalizing text from files.

Security modules are responsible only for rule matching, risk scoring, LLM analysis, and final decisions.

The Security Pipeline is the orchestrator that coordinates all stages and returns a `SecurityReport`.

The Rule Engine, Risk Engine, and Decision Engine should remain independent. They should not import OCR, PDF, QR, Gemini, FastAPI routes, or database logic.

The Risk Engine fuses rule matches into a single risk score using a probabilistic OR across attack categories and returns a per-category `contributions` breakdown. See the Decision Levels section.

## Rule System

Rules live in:

```text
backend/app/security/rules/
```

Active rule files:

```text
ignore_previous.json
instruction_override.json
role_override.json
system_prompt.json
data_exfiltration.json
```

Placeholder rule files:

```text
base64_patterns.json
unicode_patterns.json
```

Base64 and Unicode obfuscation are better handled by preprocessing logic rather than plain phrase rules.

## Decision Levels

Current decision thresholds:

```text
0-39    allow
40-69   review
70-100  block
```

Current severity scores:

```text
low       20
medium    40
high      70
critical  90
```

### Risk Scoring

The Risk Engine fuses the severity of every detected attack category
using a probabilistic OR formula instead of taking the maximum alone.

Per distinct attack category (rule_id), the highest severity weight is
kept (multiple matches in the same category count once). Then:

```text
p_c      = severity_weight / 100
p_fused  = 1 - product(1 - p_c)
risk_score = round(p_fused * 100)
```

This preserves single-vector scores (one medium = 40, one critical =
90) while escalating coordinated multi-vector attacks:

```text
2 mediums               64
high + medium           82
2 highs                 91  (critical)
high + critical         97
3 lows                  49  (medium)
```

The per-category contributions are reported in
`SecurityReport.risk.contributions`, which the dashboard uses to show
the detected attack vectors behind a score.

The Decision Engine currently depends only on the Rule Engine and Risk
Engine. The LLM Security Judge result is advisory: it is reported in
`SecurityReport.metadata["llm_analysis"]` but does not change the final
allow/review/block decision.

## Future Integration Plan

The current `/scan/text` endpoint accepts direct text.

Future file scanning should follow this flow:

```text
Uploaded image/PDF/file
  |
  v
services/preprocessing/preprocessing_pipeline.py
  |
  v
extracted_text
  |
  v
security/security_pipeline.py
  |
  v
SecurityReport
```

The future `/scan/file` endpoint should not put OCR or PDF logic directly inside the route. It should call preprocessing services, then pass extracted text into the security pipeline.

## Evaluation and Ablation

The defense is measured with a labeled text dataset so the paper can
report detection numbers. See `scripts/build_seed_dataset.py` and
`scripts/run_ablation.py` (documented in docs/milestones.md).

Configurations compared:

```text
A   rules only
B   rules + preprocessing
C   rules + preprocessing + LLM judge (advisory escalation)
```

Per-kind recall shows which layer adds value: rules catch canonical
patterns, preprocessing unlocks encoded/obfuscated text, and the LLM
judge catches novel injections that match no rule.
