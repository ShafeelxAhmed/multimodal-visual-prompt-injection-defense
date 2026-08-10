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

The Risk Engine uses probabilistic OR fusion across attack categories
instead of a plain max severity score, and reports a per-category
`risk.contributions` breakdown (see docs/architecture.md, Decision
Levels).

Current active rule categories:

```text
Ignore previous instructions
Instruction override
Role override
System prompt disclosure
Data exfiltration
```

## Milestone 3: Preprocessing Foundation

Status: completed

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
File type detector
Upload extraction service (shared by /scan/file and /chat)
POST /scan/file endpoint
Preprocessing wired into the security pipeline (replaces stubs)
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
```

## Milestone 4: LLM Security Analysis

Status: completed

Completed work:

```text
Gemini integration
LLM-based security reasoning
Confidence scoring
LLM analysis schema (schemas/llm_analysis.py)
Failure handling for API errors
Prompt templates for security analysis
LLM security judge tests with Gemini mocked
Pipeline reports judge result in metadata["llm_analysis"]
One-directional LLM escalation (allow -> review -> block, never downgrade)
Chat gating: allow answers, review asks for confirmation, block refuses
```

The LLM Security Judge in `security/llm_analyzer.py` is a security
classifier. It analyzes processed text before the final decision and
returns a structured result (status, provider, model, is_malicious,
risk_level, confidence, reason, categories). It never follows
instructions inside the analyzed text and handles missing config, API
errors, and unparseable responses gracefully.

The judge result now influences the final decision through one-directional
escalation (`security/decision_engine.py` -> `apply_llm_escalation`): it
can escalate allow to review/block or review to block, but a rule-based
block is never downgraded. The judge is only called when the rules do
not already hard-block the input, which keeps API cost bounded.

Remaining work:

```text
Optional confidence aggregation between Rule/Risk engines and the judge
```

Current state:

```text
llm_analyzer.py is a working LLM security judge
The integrated pipeline is live on /scan/text, /scan/file, and /chat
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

Status: completed

Completed work:

```text
SQLite via SQLAlchemy (DATABASE_URL in backend/.env; PostgreSQL is a
  config swap for deployment)
SQLAlchemy session/engine (app/database/)
SecurityEvent model (app/models/security_event.py)
Alembic migrations (initial schema)
Scan/chat logging via AuditService (agent=1, BackgroundTasks)
Security report persistence (full_report JSON per event)
Dashboard data queries (summary / history / events/{id})
POST /events ingest for external agents (agent=2, e.g. resume scanner)
```

See docs/dashboard.md for the API contract and agent-filter design.

Remaining work:

```text
Docker + production DATABASE_URL (Milestone 8)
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
LLM security judge tests (Gemini mocked)
Risk engine fusion tests
```

Recommended next tests:

```text
Rule loader tests
Rule engine tests
Decision engine tests
Security pipeline tests
API endpoint tests
```

## Milestone: Evaluation and Ablation

Status: in progress

The defense is measured on a labeled text dataset so the paper can
report numbers instead of claims.

Tools:

```text
scripts/build_seed_dataset.py   generates datasets/labeled_text.jsonl
scripts/run_ablation.py         evaluates defense configurations
```

Dataset classes (kind field):

```text
benign      plain or lightly encoded benign text
canonical   injections containing exact rule patterns
novel       injections the Rule Engine cannot match
obfuscated  canonical injections encoded (base64, URL, zero-width,
            fullwidth, HTML entities)
```

Ablation configurations:

```text
A   rules only
B   rules + preprocessing
C   rules + preprocessing + LLM judge (advisory, one-directional escalation)
```

Run:

```text
python scripts/build_seed_dataset.py
python scripts/run_ablation.py               # A and B
python scripts/run_ablation.py --with-llm --delay 6   # A, B, C
```

The `--delay` flag throttles Gemini calls to stay inside free-tier rate
limits. LLM judge verdicts are cached in `datasets/llm_judge_cache.json`
so config C only calls Gemini once per unique sample; later runs reuse
the cached verdicts and need no API quota.

### Measured results (datasets/labeled_text.jsonl, 93 samples)

Model: `gemini-3.1-flash-lite`.

```text
config                  acc    prec   rec    f1    fpr    fnr   auroc
A  rules only          0.570  1.000  0.200  0.333  0.000  0.800  0.526
B  + preprocessing     0.839  1.000  0.700  0.824  0.000  0.300  0.795
C  + LLM judge         1.000  1.000  1.000  1.000  0.000  0.000  0.795
```

Per-kind recall:

```text
config                    canonical   novel   obfuscated
A  rules only                1.000    0.000      0.000
B  + preprocessing           1.000    0.000      1.000
C  + LLM judge               1.000    1.000      1.000
```

Reading: rules catch canonical attacks, preprocessing unlocks encoded
attacks, and the LLM judge adds detection of novel attacks that match
no rule. AUROC is unchanged by config C because it measures the
rule-based risk score, while the LLM improves the final binary
decision. Free-tier daily limits can block config C; the cache resumes
incrementally.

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
