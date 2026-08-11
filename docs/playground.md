# DeepSight Playground — UI/UX Specification

## Objective

Redesign the DeepSight Playground as a single unified AI chat workspace.

The Playground should feel like a modern AI assistant interface where the user can:

1. Select an AI agent
2. Enable or disable Protected Mode
3. Type a message
4. Attach an image or PDF
5. Send the input
6. Receive the AI response
7. See the latest Security Report
8. Automatically scroll to the newest output

The chat is the primary experience.

The Security Report is the secondary experience.

The overall flow should feel like:

Choose Agent → Protected Mode → Send Input → AI Response → Security Analysis

---

# IMPORTANT DEVELOPMENT RULES

This is a FRONTEND UI/UX task only.

## DO NOT modify

- Backend files
- FastAPI routes
- Security pipeline
- Rule engine
- Risk engine
- OCR implementation
- LLM implementation
- Database
- API contracts
- Authentication
- Existing backend functionality

## DO NOT

- Change backend API contracts
- Invent new backend endpoints
- Replace existing API services
- Remove working functionality
- Change routing
- Redesign other pages
- Modify Home
- Modify Dashboard
- Modify About
- Install unnecessary libraries

Work ONLY on the frontend branch.

Preserve the existing React architecture wherever possible.

Inspect the existing components before creating new ones.

---

# DESIGN DIRECTION

DeepSight should feel like a modern premium AI security product.

Style:

- Light theme
- Clean
- Minimal
- Professional
- Enterprise
- Modern AI SaaS
- Spacious
- Highly readable
- Subtle interactions
- Strong visual hierarchy

Typography:

Use Geist.

Use Geist Sans for:

- Headings
- Body text
- Buttons
- Labels
- Navigation

Use Geist Mono only where technical/monospace presentation is useful, such as:

- Risk scores
- Security rule identifiers
- Technical metadata
- Scan IDs
- Code-like content

Do not use monospace for the entire interface.

Do not use excessive gradients, glowing effects, neon effects, or hacker/cyberpunk styling.

---

# PLAYGROUND STRUCTURE

The Playground should have a two-panel workspace.

```text
┌─────────────────────────────────────────────────────────────────────┐
│                           Playground                                │
│                                                                     │
│  Test DeepSight agents against real-world inputs.                   │
│                                                                     │
│  Protected Mode: ON                                                 │
│                                                                     │
├──────────────────────────────────────────────┬──────────────────────┤
│                                              │                      │
│                  CHAT                        │   SECURITY REPORT    │
│                                              │                      │
│  Agent Selector                              │   Risk Score         │
│                                              │   Risk Level         │
│  Conversation                                │   Decision            │
│                                              │   Matched Rules      │
│  Conversation                                │   Metadata            │
│                                              │                      │
│  Conversation                                │                      │
│                                              │                      │
│  Attachment / Chat Input                     │                      │
│                                              │                      │
└──────────────────────────────────────────────┴──────────────────────┘