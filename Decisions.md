# Decisions

## Decision: Use Python + FastAPI for backend

### What
The backend is implemented in Python using FastAPI.

### Why
FastAPI provides a lightweight, async-first REST framework with excellent developer ergonomics and automatic OpenAPI docs. It is well-suited for event-driven HTTP ingestion from a browser extension and integration with AI services.

### Technology/Library
- FastAPI

### Alternatives
- Flask (synchronous) — rejected for lack of async-first model.
- Django — heavier than required for this scope.

### Trade-off
Using FastAPI keeps the stack lightweight but requires careful async handling for longer-running AI tasks.

### Impact
This shapes the API design, deployment model, and testing approach.

## Decision: Local persistence using SQLite

### What
Use SQLite for local development and single-user deployments.

### Why
SQLite requires no separate database server, simplifies local development, and matches the project's current usage pattern.

### Technology/Library
- SQLite via SQLAlchemy

### Alternatives
- PostgreSQL — appropriate for multi-user production, but not required for local/dev flow.

### Trade-off
SQLite is simple and portable; migrating to a production DB is straightforward via SQLAlchemy.

### Impact
Database migrations and file location must be handled carefully to avoid accidental data loss.

## Decision: Optional AI Providers

### What
AI features are optional and disabled by default. Providers include `none`, `mock`, `gemini`, and `openai`.

### Why
AI can add value but must not be required for core system functionality or tracking.

### Technology/Library
- Provider abstraction implemented in `backend/app/ai/`

### Trade-off
AI integrations are usability enhancements; keep them optional to avoid blocking core features.

### Impact
AI keys are not committed to the repository and must be provided via environment variables.
