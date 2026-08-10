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

There are two AI security layers. They are not the same component:

1. **LLM Security Judge** (pre-decision analysis)

   Location: `backend/app/security/llm_analyzer.py`

   A security classifier that asks Gemini whether the processed text is
   malicious before the final decision is made. Its result is reported in
   `SecurityReport.metadata["llm_analysis"]` and influences the final
   decision through one-directional escalation
   (`apply_llm_escalation` in `decision_engine.py`): the judge can escalate
   allow to review/block or review to block, but it can never downgrade a
   rule-based block. The judge is skipped entirely when the rules already
   hard-block the input.

2. **Chat secure prompting** (post-decision final-response protection)

   Location: `backend/app/api/chat.py`, `backend/app/services/secure_llm_service.py`

   A final AI response layer that runs the full security pipeline first and
   then gates the final Gemini answer: allowed inputs are answered, review
   inputs ask the user to confirm before answering, and blocked inputs are
   refused without making any LLM call. The security context (decision,
   risk level, confirmed-review notice) is injected into the prompt so the
   final model knows how the input was classified.

These are separate layers but both are wired into the unified pipeline.

## Current Text Scan Flow

```text
POST /scan/text  |  POST /scan/file (multipart image/PDF)
  |
  v
scan_routes.py -> chat.py uses the same pipeline via ChatService
  |
  v
security_pipeline.py (analyze_security)
  |
  v
text_extractor.py (text) | preprocessing_pipeline.py (OCR/PDF/QR)
  |
  v
text_preprocessor.py (normalize_text: de-obfuscation)
  |
  v
rule_engine.py
  |
  v
risk_engine.py
  |
  v
llm_analyzer.py (LLM Security Judge, only when not already blocked)
  |
  v
decision_engine.py (make_decision + apply_llm_escalation)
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

Current route modules:

```text
scan_routes.py   POST /scan/text, POST /scan/file
chat.py          POST /chat, POST /chat/secure, POST /chat/insecure
                 (multipart; /chat and /chat/secure run the gated
                 pipeline, /chat/insecure bypasses it)
resume_routes.py POST /resume/analyze, POST /resume/analyze/insecure
```

The API layer stays thin. It validates requests, handles file uploads
(via the shared upload service), calls the pipeline, and returns the
response.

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

### Persistence Layer

Location:

```text
backend/app/database/     SQLAlchemy engine, session, Alembic config
backend/app/models/       SQLAlchemy ORM models
backend/app/services/audit_service.py
```

Responsible for recording security events and serving the dashboard.

Every scan (`/scan/text`, `/scan/file`) and every chat (`/chat`,
including blocked ones) is written to the `security_events` table via
`AuditService` in a FastAPI `BackgroundTasks` hook, so the response is
never blocked by DB writes. External agents (e.g. the resume-scanner
agent) push their results through `POST /events`, tagged `agent=2`.

Each event carries an `agent` dimension so the dashboard can show
per-agent or combined ("All") stats. Our own scans/chats are `agent=1`.
See docs/dashboard.md for the full data model and API contract.

Schema is managed with Alembic migrations (SQLite locally,
`DATABASE_URL` swaps to PostgreSQL for deployment).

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

## Integrated Endpoint Flow

All endpoints share the unified security pipeline. The scan endpoints
return a `SecurityReport`; the chat endpoint runs the same pipeline and
then gates the final LLM answer:

```text
POST /scan/text     (JSON body)      -> SecurityReport
POST /scan/file     (multipart)      -> SecurityReport
POST /chat          (multipart)      -> ChatResponse (allow/review/block gating)
POST /chat/secure   (multipart)      -> alias of /chat (protection ON)
POST /chat/insecure (multipart)      -> ChatResponse, no pipeline (protection OFF)
POST /resume/analyze          -> resume report (full pipeline, agent 2)
POST /resume/analyze/insecure -> resume report (neutral, agent 2)
GET  /dashboard/summary    -> widget aggregates (agent filter)
GET  /dashboard/history    -> paged event list (filters)
GET  /dashboard/events/{id}-> full stored record + report
POST /events               -> ingest for external agents (agent=2)
```

`/scan/file` and the chat routes accept images and PDFs. Uploaded files
are saved temporarily, classified by `file_detector.py`, and run through
the preprocessing pipeline (OCR, PDF extraction, QR, text normalization)
via the shared `upload_service.py`. The heavy extraction libraries are
imported lazily inside the endpoint so the rest of the app starts
without them.

The chat protection toggle is a route-level switch:

- `/chat` and `/chat/secure` run the full pipeline and gate the answer.
- `/chat/insecure` bypasses the pipeline: an uploaded file is sent to
  Gemini as raw inline bytes (`LLMService.generate_multimodal_response`,
  native image/PDF vision) and `ocr_text` is sent through a plain
  untagged prompt (`prompt_builder.build_insecure_prompt`) with no
  security rules. Insecure chats and insecure resume scans are still
  audited as `chat_insecure` / `agent_scan` events flagged
  `metadata["insecure"]=true`.

Scans and chats are recorded to the database in the background by the
`AuditService`; the dashboard reads those records back.

The chat gating contract is:

```text
allow   -> answer the user with the secure prompt
review  -> return needs_confirmation; frontend asks the user
           to confirm, then re-sends with confirmed=true
block   -> refuse; no final LLM call is made
```

## Evaluation and Ablation

The defense is measured with a labeled text dataset so the paper can
report detection numbers. See `scripts/build_seed_dataset.py` and
`scripts/run_ablation.py` (documented in docs/milestones.md).

Configurations compared:

```text
A   rules only
B   rules + preprocessing
C   rules + preprocessing + LLM judge (one-directional escalation)
```

Per-kind recall shows which layer adds value: rules catch canonical
patterns, preprocessing unlocks encoded/obfuscated text, and the LLM
judge catches novel injections that match no rule.
