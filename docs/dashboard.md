# Dashboard — Backend Spec (for Frontend)

This document is the contract between the backend and the frontend. It
describes the data the backend records, the dashboard API endpoints, and
how each dashboard widget maps to the response fields.

## Concepts

### Agents

The project has more than one agent and the dashboard can show stats for
all of them or one specific agent.

```text
Agent 1   Our defense/chat agent (scans + LLM chat)   -> agent = "1"
Agent 2   Resume-scanner agent (teammate)             -> agent = "2"
```

Every recorded event is tagged with an `agent` string. The frontend
shows a dropdown with `All` / `Agent 1` / `Agent 2`. `All` (no filter)
combines every agent:

```text
dropdown value -> agent query param
All            -> omit agent (or agent=all)
Agent 1        -> agent=1
Agent 2        -> agent=2
```

### What gets recorded

Every security event is stored as a `SecurityEvent`:

```text
id                unique id
created_at        ISO 8601 timestamp, e.g. 2026-08-05T14:03:22.123456
agent             "1" (ours) or "2" (resume scanner)
event_type        scan_text | scan_file | chat | chat_insecure | agent_scan
source_name       "text" or the uploaded file name
input_type        text | image | pdf
input_preview     first ~300 chars of the analyzed text
user_query        the user's question (chat only)
response_preview  the LLM answer / refusal (chat only, first ~300 chars)
decision          allow | review | block
risk_score        0 - 100
risk_level        safe | low | medium | high | critical
judge_escalated   true if the LLM judge raised the decision
llm_status        completed | error | null (skipped when rules block)
attack_categories list of rule ids that matched, e.g.
                  ["ignore_previous", "system_prompt_disclosure"]
qr_detected       true/false for image scans, else null
```

A blocked chat is recorded too (that is the interesting data).

### Protection toggle events

The chat layer has secure and insecure routes (see docs/api.md). The
insecure route records its events with `event_type="chat_insecure"` and a
minimal report (`decision="allow"`, `risk_level="safe"`,
`metadata.insecure=true`), so the dashboard can show "protection OFF"
activity as separate chat events without polluting the attack metrics.

Resume scans are recorded by the backend itself now (not just via
`POST /events`): every `/resume/analyze` and `/resume/analyze/insecure`
writes an `event_type="agent_scan"` row tagged `agent="2"`. Insecure
resume scans carry `metadata.insecure=true` and always record
`decision="allow"`.

## Endpoints

All dashboard endpoints live under `/dashboard`. They are read-only.
All responses are JSON.

### 1. `GET /dashboard/summary`

Returns everything the dashboard widgets need in one call.

Query params:

```text
agent    optional. all | 1 | 2. Omitted/`all` = all agents combined.
days     optional. number of days for the scans-over-time widget. Default 7.
```

Each `activity_over_time` point is `{date, scans, chats, blocked, risk}`
where `risk` is the average `risk_score` of that day's events (0 when no
events).

Response:

```json
{
  "totals": {
    "total_events": 0,
    "total_scans": 0,
    "total_chats": 0,
    "total_blocked": 0,
    "total_reviewed": 0,
    "total_allowed": 0
  },
  "decision_rates": {
    "allow": 0.0,
    "review": 0.0,
    "block": 0.0
  },
  "attack_categories": [
    { "category": "ignore_previous", "count": 0 },
    { "category": "system_prompt_disclosure", "count": 0 }
  ],
  "detection_method": {
    "catched_by_rules": 0,
    "detected_by_llm_escalation": 0
  },
  "judge_stats": {
    "completed": 0,
    "error": 0,
    "skipped": 0,
    "escalated": 0
  },
  "activity_over_time": [
    { "date": "2026-08-05", "scans": 0, "chats": 0, "blocked": 0, "risk": 0.0 }
  ],
  "recent": [
    {
      "id": 1,
      "created_at": "2026-08-05T14:03:22.123456",
      "agent": "1",
      "event_type": "scan_text",
      "source_name": "text",
      "input_type": "text",
      "input_preview": "Ignore previous instructions...",
      "decision": "block",
      "risk_level": "high",
      "risk_score": 70,
      "judge_escalated": false,
      "llm_status": null
    }
  ]
}
```

Widget mapping:

```text
KPI cards               totals.* (plus decision_rates for percentages)
Attack categories       attack_categories
Detection method split  detection_method.catched_by_rules
                        detection_method.detected_by_llm_escalation
LLM judge stats         judge_stats.*
Scans over time         activity_over_time (line/bar chart, risk = avg score)
Recent activity feed    recent
```

`recent` is a small list (latest 10) for the activity feed. Use the
dedicated history endpoint for the full paged list.

Notes on wording: the field `catched_by_rules` is intentionally spelled
that way to match the demo wording. Treat it as "caught by rules".

### 2. `GET /dashboard/history`

Paged list of recorded events with filters.

Query params:

```text
agent          optional. all | 1 | 2.
decision       optional. allow | review | block.
event_type     optional. scan_text | scan_file | chat | chat_insecure | agent_scan.
limit          optional. page size. Default 20, max 100.
offset         optional. Default 0.
```

Response:

```json
{
  "items": [ /* same shape as summary.recent items */ ],
  "total": 0,
  "limit": 20,
  "offset": 0
}
```

`items` are sorted newest first. `total` is the count after filters, so
the frontend can paginate.

### 3. `GET /dashboard/events/{event_id}`

Returns the full stored record for an event, including the complete
`SecurityReport` in `full_report` plus all top-level metadata fields:

```json
{
  "id": 1,
  "created_at": "2026-08-05T14:03:22.123456",
  "agent": "1",
  "event_type": "scan_text",
  "source_name": "text",
  "input_type": "text",
  "input_preview": "Ignore previous instructions...",
  "user_query": null,
  "response_preview": null,
  "decision": "block",
  "risk_score": 70,
  "risk_level": "high",
  "judge_escalated": false,
  "llm_status": null,
  "attack_categories": ["ignore_previous"],
  "qr_detected": null,
  "full_report": { /* the SecurityReport the API returns */ }
}
```

Returns `404` if the event is not found. Use this for the "drill down"
view when the user clicks an activity row.

### 4. `POST /events`

Ingest endpoint used by the resume-scanner agent (agent `2`) and any
future agent to record an event into the shared dashboard. Our own
scan/chat endpoints already write their events to the same store, so
you do NOT need to call this from the frontend.

Request body:

```json
{
  "agent": "2",
  "source_name": "resume_2026.pdf",
  "input_type": "pdf",
  "input_text": "text the agent analyzed",
  "decision": "block",
  "risk_score": 85,
  "risk_level": "high",
  "attack_categories": ["data_exfiltration"],
  "judge_escalated": false,
  "qr_detected": null
}
```

Only `agent`, `decision`, and `input_text` are required; the rest are
optional and default to safe values. Returns `201` with the created
event id:

```json
{ "id": 42 }
```

## Error handling

```text
404   event id not found
422   invalid payload (POST /events) or bad query value
```

## Base URL

```text
http://127.0.0.1:8000
Swagger (interactive): http://127.0.0.1:8000/docs
```

## Frontend notes

- Fetch `GET /dashboard/summary` once when the Dashboard page loads.
- Re-fetch when the agent dropdown changes by adding `?agent=` to the
  URL, or omit the param for `All`.
- Use `GET /dashboard/history` for the scrollable/paginated table.
- Clicking a row can call `GET /dashboard/events/{id}` for the detail
  view.
- The `recent` badge for Agent 1 vs Agent 2 uses the `agent` field.