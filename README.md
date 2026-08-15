# ScamShield Voice

An explainable AI and voice-security copilot that highlights social-engineering scam signals in suspicious conversations.

## Problem

Scammers increasingly use calls and voice messages to impersonate banks, delivery services, employers, and government agencies. They create urgency, threaten account consequences, and ask for OTPs, money, or remote access before a person has time to assess the situation. These tactics can be difficult to recognize while a conversation is unfolding.

## Solution

ScamShield Voice turns a transcript into an understandable safety assessment. It can accept speech through a configurable transcription provider or text directly, identify suspicious social-engineering signals, classify the likely scam pattern, and calculate a deterministic 0–100 risk score. The dashboard shows the evidence, score contributions, conversation timeline, and practical safety guidance.

The included Demo Mode runs fully offline so the core experience remains reliable at a hackathon.

## Key Features

- Voice analysis through configurable speech-to-text providers
- Structured AI scam detection with validated outputs
- Explainable, deterministic risk scoring
- Scam classification, including bank impersonation, KYC fraud, job scams, and delivery scams
- Progressive analysis as transcript segments arrive
- English, Hindi, and Hinglish-aware normalization and recommendations
- Optional text-to-speech safety warnings
- Offline Demo Mode with five guided scenarios

## Architecture

```mermaid
flowchart LR
    A[Voice message, microphone, or text] --> B[React + Vite dashboard]
    B --> C[FastAPI API]
    C --> D[Speech-to-text provider]
    D --> E[Transcript segments]
    E --> F[Structured AI analyzer]
    E --> G[Signal extraction and normalization]
    F --> G
    G --> H[Deterministic risk engine]
    H --> I[Score, evidence, timeline, and recommendation]
    I --> J[Text-to-speech provider or visual warning]
```

The AI analyzer is used for structured semantic analysis when configured. The numerical risk score always comes from the deterministic risk engine, not the LLM.

## Tech Stack

| Area | Technology |
| --- | --- |
| Frontend | React, Vite, modern responsive CSS, Vitest |
| Backend | Python, FastAPI, Pydantic, pytest |
| AI | Optional OpenAI-compatible structured-output analyzer |
| Speech | Provider abstractions for speech-to-text and text-to-speech |
| Database | None required for the MVP; conversations use bounded in-memory storage | 
| Deployment | Runs locally; frontend static hosting and an ASGI backend can be deployed independently |

## Risk Engine

The risk engine is deterministic and tunable. It detects configured signals such as impersonation, urgency, fear or threats, credential requests, financial requests, suspicious links, remote-access requests, secrecy requests, identity-verification pressure, and unusual payment methods.

Each unique piece of evidence contributes a configured amount once. Duplicate evidence is not repeatedly counted, and the final score is capped at 100.

| Score | Level |
| --- | --- |
| 0–29 | LOW |
| 30–59 | MEDIUM |
| 60–79 | HIGH |
| 80–100 | CRITICAL |

The response includes every detected signal, its evidence, severity, and score contribution so the user can understand why the assessment changed. A risk level indicates potential concern, not proof of fraud.

## AI Pipeline

```text
Speech
  -> transcription
  -> structured AI analysis (when configured)
  -> signal extraction and normalization
  -> deterministic risk engine
  -> safety recommendation
  -> optional voice warning
```

The AI layer identifies claimed identity, caller intent, scam type, suspicious requests, and supporting evidence. Pydantic validates its structured output. If a provider response is malformed or unavailable, the API returns a controlled error instead of exposing internal details or crashing.

## Demo

Demo Mode is intentionally independent of microphones, API credentials, databases, and internet access. Select a scenario in the dashboard and it progressively reveals timestamped segments, risk changes, signals, timeline entries, and the final recommendation.

1. **Bank OTP scam** — fake bank identity, account-blocking pressure, and an OTP request.
2. **Fake KYC scam** — expired-KYC pressure and a suspicious verification link.
3. **Job scam** — a job-selection claim followed by a registration-fee request.
4. **Delivery scam** — a delivery problem used to push a payment or link action.
5. **Legitimate bank support** — a low-risk support interaction that does not request credentials.

## Setup

Prerequisites: Node.js 20+ and Python 3.11+.

```powershell
# From the repository root: create local configuration.
Copy-Item .env.example .env

# Frontend
cd frontend
npm install
npm run dev
```

In a second PowerShell window, from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

Open `http://localhost:5173`. The backend health endpoint is `http://127.0.0.1:8000/health`.

Demo Mode works without provider credentials. Configure the optional providers only when testing live transcription, synthesis, or AI enrichment.

## Environment Variables

Copy `.env.example` to `.env` and keep `.env` uncommitted. All provider credentials are backend-only.

| Variable group | Purpose |
| --- | --- |
| `APP_ENV`, `LOG_LEVEL` | Application environment and logging level |
| `FRONTEND_ORIGIN`, `FRONTEND_ORIGINS` | Explicit allowed frontend origins for CORS |
| `CONVERSATION_TTL_SECONDS` | Lifetime for temporary in-memory conversation context |
| `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` | Optional OpenAI-compatible AI analyzer configuration |
| `STT_API_KEY`, `STT_BASE_URL`, `STT_MODEL`, `STT_TIMEOUT_SECONDS`, `STT_MAX_FILE_SIZE_BYTES` | Optional transcription provider configuration and upload limit |
| `TTS_API_KEY`, `TTS_BASE_URL`, `TTS_MODEL`, `TTS_VOICE`, `TTS_TIMEOUT_SECONDS` | Optional speech-synthesis provider configuration |

Use HTTPS provider URLs in deployed environments. Local HTTP is supported only for localhost development endpoints.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Service availability check |
| `POST` | `/api/analyze` | Analyze supplied transcript segments with deterministic scoring |
| `POST` | `/api/demo/analyze` | Return deterministic analysis for a supported demo payload |
| `POST` | `/api/transcribe` | Validate and transcribe a supported uploaded audio file |
| `POST` | `/api/tts` | Generate a short safety-warning audio response when a TTS provider is configured |
| `POST` | `/api/conversations` | Start a temporary progressive-analysis conversation |
| `GET` | `/api/conversations/{conversation_id}` | Retrieve temporary conversation state |
| `POST` | `/api/conversations/{conversation_id}/segments` | Add transcript segments and return the updated assessment |

Transcription and TTS endpoints return safe, user-facing errors when their optional providers are unavailable.

## Testing

The following checks were verified in this repository:

```powershell
python -m pytest
python -m compileall -q backend

cd frontend
npm test
npm run build
npm audit

cd ..
python -m pip check
```

Results: backend tests passed (**49 passed**); frontend tests passed (**11 passed**); the Vite production build completed; `npm audit` reported no known vulnerabilities; and `pip check` reported no broken requirements.

## Security

- Secrets are supplied through environment variables and are never sent to frontend clients.
- The repository excludes `.env` files and avoids logging credentials or raw transcript content.
- Audio uploads are size-limited, type-validated, signature-checked, and processed in memory by default.
- CORS uses explicit origins rather than a credentialed wildcard policy.
- Provider URLs are validated to reduce unsafe endpoint configuration.
- AI output is schema-validated, transcript content is treated as untrusted input, and unsafe recommendations that encourage sharing credentials are rejected.
- Temporary conversation state expires automatically. Persistent raw audio or transcript storage is not part of the MVP.

ScamShield is a safety-assistance prototype. It must not be treated as a replacement for a bank, law enforcement, or professional cybersecurity services. Users should never share OTPs, PINs, passwords, CVVs, authentication codes, or private keys with an unsolicited caller.

## Codex Development

Codex was used as a development collaborator to:

- shape the React/FastAPI architecture and MVP scope;
- implement modular frontend components, backend services, provider abstractions, and the deterministic risk engine;
- debug build and validation issues;
- add and run frontend, backend, risk-engine, speech, AI-service, and demo tests;
- review high- and medium-severity security concerns; and
- iterate on the dashboard hierarchy and offline demo flow for the hackathon presentation.

## Limitations

- The dashboard's Demo Mode uses curated, static scenarios; it is not a live call-monitoring system.
- The browser microphone controls are demo-oriented; a production-ready live capture and streaming connection is not included.
- External speech and AI features require compatible configured providers; no live provider is required for the demo.
- The current deterministic analyzer and language heuristics are optimized for an MVP and can produce false positives or false negatives.
- English, Hindi, and Hinglish support is limited to the implemented normalization and detection patterns.
- Conversation state is temporary in-memory storage, not durable multi-user persistence.
- A public deployment should add appropriate authentication and rate limiting around provider-backed endpoints.

## Future Scope

- Real-time streaming transcription and progressive risk updates
- Broader multilingual support and locale-specific safety guidance
- Stronger threat intelligence and organization-verification signals
- On-device privacy-preserving analysis options
- Telecom and call-platform integration
- Production-grade live recorder, authentication, and abuse protections
