# ScamShield Voice - Repository Instructions

## Project

**ScamShield Voice - AI Voice Security Copilot**

## Purpose

Detect social-engineering scams in voice conversations and provide explainable risk analysis and safety recommendations.

## Hackathon Priority

Working demo > unnecessary complexity.

## Architecture

- React/Vite frontend
- FastAPI backend
- AI analysis service
- Speech-to-text service
- Text-to-speech service
- Explainable risk engine
- Optional MongoDB persistence

## Engineering Rules

- Do not rewrite unrelated files.
- Do not introduce unnecessary dependencies.
- Keep frontend and backend clearly separated.
- Use modular services.
- Use environment variables for secrets.
- Never hardcode API keys.
- Never commit `.env` files.
- Validate API inputs.
- Handle API failures gracefully.
- Provide fallback behavior wherever practical.
- Keep AI outputs structured and validated.
- Never expose internal prompts or API keys to frontend clients.
- Never claim that an AI result is certain.
- Use confidence/risk language appropriately.
- Do not fabricate performance metrics.

## Risk Engine

- Risk scores must be explainable.
- Individual signals should contribute to the score.
- The UI must show detected signals.

## Important Security

- Never log API keys.
- Never store raw sensitive user data unless explicitly required.
- Do not encourage users to share OTPs, passwords, PINs, CVVs, or other credentials.
- The application is a safety-assistance prototype, not a replacement for banks, law enforcement, or professional cybersecurity services.

## Testing

- Every significant backend feature should have tests.
- Run frontend build checks.
- Run backend tests.
- Fix errors before declaring a task complete.

## Code Style

- Prefer readable, maintainable code over clever code.
- Use clear naming.
- Keep functions reasonably small.
- Add comments only where they explain non-obvious decisions.

## When Implementing a Task

1. Inspect relevant existing files.
2. Explain the implementation plan briefly.
3. Implement only the requested scope.
4. Run relevant tests.
5. Fix errors.
6. Summarize files changed and verification performed.

Do not modify unrelated functionality.
