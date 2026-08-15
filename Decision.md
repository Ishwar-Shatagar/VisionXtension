# Decision Index

| ID | Decision | Status |
|---|---|---|
| DEC-001 | FastAPI Web Framework for Backend | Accepted |
| DEC-002 | Streamlit for Analytics & Control Dashboard | Accepted |
| DEC-003 | SQLite for Development & PostgreSQL Target for Production | Accepted |
| DEC-004 | SQLAlchemy ORM for Database Management | Accepted |
| DEC-005 | EasyOCR for Optical Character Recognition | Accepted |
| DEC-006 | OpenCV & Pillow for Image Preprocessing | Accepted |
| DEC-007 | AI Provider Abstraction Layer (Mock & Real AI) | Accepted |
| DEC-008 | Opt-In Privacy & Pre-Capture Redaction Engine | Accepted |
| DEC-009 | Real-Time Browser State & Tab History Intelligence Engine | Accepted |

---

## DEC-001 — FastAPI Web Framework for Backend

### Date
2026-08-14

### Status
Accepted

### Decision
Use FastAPI (Python 3.11+) as the core backend REST API framework for VisionXtension.

### Why
VisionXtension requires low-latency endpoint handling for Chrome Extension events (tab switches, screenshot ingestion, classification requests) and asynchronous task execution for visual processing. FastAPI offers native async support, automated OpenAPI documentation, high performance (built on Starlette and Pydantic), and clean dependency injection.

### Technology / Library / Framework
Python 3.11, FastAPI, Uvicorn (ASGI server).

### Why This Technology
- Native `async/await` allows non-blocking screenshot processing and AI background tasks.
- Pydantic v2 integration enforces strict API data validation.
- Auto-generated Swagger/OpenAPI docs simplify extension-backend integration testing.

### Alternatives Considered
- Flask
- Django REST Framework
- Node.js / Express

### Why Not the Alternatives
- Flask lacks async performance out of the box and requires manual validation schemas.
- Django is overly heavy for microservice backend design and ORM setup.
- Node.js would split our language ecosystem (Python is required for CV/PyTorch/OCR/Analytics).

### Trade-off
Requires ASGI setup (Uvicorn) and careful async/sync boundary management when calling CPU-bound OpenCV/OCR code.

### Impact
`backend/app/main.py`, `backend/app/routes/`

### Consequences
- Fast API execution and straightforward schema definitions.
- Heavy OCR/Visual AI logic must be dispatched to thread pools to prevent blocking the main event loop.

### Implementation
Implemented in `backend/app/main.py` and modular route definitions under `backend/app/routes/`.

---

## DEC-002 — Streamlit for Analytics & Control Dashboard

### Date
2026-08-14

### Status
Accepted

### Decision
Use Streamlit along with Plotly and Pandas for building the VisionXtension user control panel and analytics dashboard.

### Why
VisionXtension requires rich, interactive charts (heatmaps, timelines, category breakdowns, productivity score indicators) and privacy settings controls. Streamlit allows pure Python dashboard development with fast iterations and seamless Plotly visual integration.

### Technology / Library / Framework
Streamlit, Plotly, Pandas.

### Why This Technology
- Rapid development of interactive data visualizations without React/Vue frontend overhead.
- Direct execution of Python data analysis pipelines for insights and anomaly detection.
- Excellent support for multi-page layouts and real-time metric cards.

### Alternatives Considered
- Custom React / Next.js app
- Dash by Plotly

### Why Not the Alternatives
- React requires maintaining a separate JavaScript/TypeScript codebase for the frontend.
- Dash requires more complex state management boilerplates compared to Streamlit.

### Trade-off
Streamlit re-executes scripts on user interaction, requiring light caching (`st.cache_data`) for smooth rendering.

### Impact
`dashboard/app.py`, `dashboard/components/`, `dashboard/charts/`

### Consequences
Unified Python stack across Backend, AI/CV, Analytics, and Dashboard.

### Implementation
Implemented in `dashboard/app.py`.

---

## DEC-003 — SQLite for Development & PostgreSQL Target for Production

### Date
2026-08-14

### Status
Accepted

### Decision
Use SQLite as the local development database and support PostgreSQL for production deployments.

### Why
SQLite provides zero-configuration local persistence, allowing VisionXtension to run locally out-of-the-box without requiring docker-compose or database daemon setups.

### Technology / Library / Framework
SQLite 3 (via SQLAlchemy), PostgreSQL (production target via `psycopg2-binary`).

### Why This Technology
- File-based SQLite database simplifies initial setup, automated testing, and developer experience.
- SQL abstraction layer allows seamless transition to PostgreSQL in production.

### Alternatives Considered
- MySQL / MariaDB
- MongoDB (NoSQL)

### Why Not the Alternatives
- Relational schema (User -> Session -> Activity -> AI Analysis) is ideal for structured analytics queries.
- NoSQL lacks native relational integrity for user privacy preferences and daily summaries.

### Trade-off
SQLite does not support concurrent write operations under heavy loads; mitigated by single-user local deployment and SQLAlchemy transaction management.

### Impact
`backend/app/db.py`, `backend/app/models/`

### Consequences
Easy setup for developers; production migration simply requires updating `DATABASE_URL` in `.env`.

### Implementation
`backend/app/db.py` handles dynamic connection string loading via `config.py`.

---

## DEC-004 — SQLAlchemy ORM for Database Management

### Date
2026-08-14

### Status
Accepted

### Decision
Use SQLAlchemy (v2.0+) with Pydantic schemas for data access and object-relational mapping.

### Why
Decouples backend business logic from underlying database engines and provides declarative schema definitions.

### Technology / Library / Framework
SQLAlchemy 2.0, Pydantic 2.x.

### Why This Technology
- Strongly typed ORM models with standard relationships.
- Clean integration with FastAPI dependency injection (`get_db` session provider).

### Alternatives Considered
- Peewee
- Raw SQL queries
- Tortoise ORM

### Why Not the Alternatives
- Raw SQL is prone to injection risks and database dialect lock-in.
- SQLAlchemy is the industry standard for Python FastAPI applications.

### Trade-off
Slight ORM abstraction overhead compared to raw SQL queries.

### Impact
`backend/app/models/models.py`, `backend/app/schemas/schemas.py`

### Consequences
Consistent model definitions across activities, sessions, insights, alerts, and settings.

### Implementation
Implemented in `backend/app/models/models.py`.

---

## DEC-005 — EasyOCR for Optical Character Recognition

### Date
2026-08-14

### Status
Accepted

### Decision
Use EasyOCR as the core optical character recognition engine with fallbacks/abstractions.

### Why
Extracting text from user active tabs/screenshots is vital for understanding page content when page titles or metadata are vague (e.g. video titles, documentation sections, coding IDE windows).

### Technology / Library / Framework
EasyOCR, PyTorch, OpenCV.

### Why This Technology
- Pure Python / PyTorch integration with support for 80+ languages.
- High accuracy on UI text, browser headings, and web page content without requiring external system binary dependencies (like Tesseract C++ binaries).

### Alternatives Considered
- PyTesseract
- Cloud OCR APIs (Google Cloud Vision, AWS Rekognition)

### Why Not the Alternatives
- PyTesseract requires users to manually install `tesseract` OS binaries on Windows/Mac/Linux.
- Cloud APIs violate offline privacy requirements and incur per-request monetary costs.

### Trade-off
First OCR call downloads engine model weights; CPU execution can take 0.5 - 1.5 seconds per screenshot (ran asynchronously).

### Impact
`backend/app/ai/ocr.py`

### Consequences
Privacy-preserving local text extraction without sending screenshots to third-party OCR servers.

### Implementation
`backend/app/ai/ocr.py` wraps EasyOCR with graceful fallback mechanisms.

---

## DEC-006 — OpenCV & Pillow for Image Preprocessing

### Date
2026-08-14

### Status
Accepted

### Decision
Use OpenCV (`opencv-python-headless`) and Pillow for screenshot resizing, cropping, grayscale conversion, and privacy redaction.

### Why
Before feeding screenshots into OCR or Visual AI models, images must be preprocessed (e.g. resized to lower resolution, converted to grayscale for OCR contrast enhancement, redacting password fields or designated sensitive regions).

### Technology / Library / Framework
OpenCV (`cv2`), PIL (`Pillow`), NumPy.

### Why This Technology
- Standard, ultra-fast image processing primitives in C/C++ with Python bindings.
- Fast memory-buffer image manipulation without disk writes.

### Alternatives Considered
- Pure PIL
- Scikit-Image

### Why Not the Alternatives
- OpenCV provides optimized array operations needed for thresholding and layout analysis.

### Trade-off
Additional native library dependency (`opencv-python-headless`).

### Impact
`backend/app/ai/vision.py`, `backend/app/ai/image_processing.py`

### Consequences
Efficient in-memory image transformation before discard.

### Implementation
`backend/app/ai/vision.py`

---

## DEC-007 — AI Provider Abstraction Layer (Mock & Real AI)

### Date
2026-08-14

### Status
Accepted

### Decision
Create a unified `AIProvider` abstract interface class that supports both a zero-dependency `MockAIProvider` and a `RealAIProvider`.

### Why
VisionXtension must run out-of-the-box without requiring users to supply expensive LLM/Vision API keys. When an API key (e.g., OpenAI GPT-4o / Vision or local Ollama) is configured, the system seamlessly switches to real visual contextual inference.

### Technology / Library / Framework
Python `abc.ABC`, `MockAIProvider`, `RealAIProvider`.

### Why This Technology
- Polarity design pattern allows zero-config startup (`AI_PROVIDER=mock`).
- Switching AI backends requires zero code changes in routes or dashboard UI.

### Alternatives Considered
- Hardcoded OpenAI calls
- LangChain abstraction

### Why Not the Alternatives
- Hardcoding breaks offline/mock functionality.
- LangChain adds heavy unnecessary dependencies and version instability.

### Trade-off
Mock provider uses heuristic fallback rules (domain + title + keyword match) which are fast but less expressive than true multimodal LLMs.

### Impact
`backend/app/ai/base.py`, `backend/app/ai/mock_provider.py`, `backend/app/ai/real_provider.py`

### Consequences
Guaranteed app startup and high reliability even when offline or without API credits.

### Implementation
Implemented in `backend/app/ai/`.

---

## DEC-008 — Opt-In Privacy & Pre-Capture Redaction Engine

### Date
2026-08-14

### Status
Accepted

### Decision
All browser monitoring and screenshot capture features MUST be strictly opt-in (OFF by default). Sensitive domains (banking, private webmail, auth pages) are filtered BEFORE screenshot capture or metadata collection. Screenshots are never saved to disk by default.

### Why
VisionXtension is a consent-based personal productivity and contextual awareness system, NOT surveillance software. Protecting user privacy and sensitive data is paramount.

### Technology / Library / Framework
Custom Python privacy filter service (`backend/app/privacy/filter.py`) and Chrome extension content/background guards.

### Why This Technology
- Domain blacklist & regex matching checked prior to triggering tab capture.
- In-memory processing guarantees zero residual image leaks on disk.

### Alternatives Considered
- Post-capture AI redaction
- Server-side domain blocking only

### Why Not the Alternatives
- Capturing sensitive screenshots before filtering creates security vulnerability vectors.

### Trade-off
If a sensitive site is missing from default exclusion list, user must manually add it to Privacy Settings.

### Impact
`extension/background.js`, `backend/app/privacy/filter.py`

### Consequences
Strict adherence to privacy principles and transparent user consent architecture.

### Implementation
`backend/app/privacy/filter.py` & extension settings.

---

## DEC-009 — Real-Time Browser State & Tab History Intelligence Engine

### Date
2026-08-15

### Status
Accepted

### Decision
Implement real-time browser open tab/window snapshot tracking and per-domain tab history intelligence aggregation (revisit frequency, average session duration, open status, first/last opened timestamps).

### Why
Users need real-time awareness of their open browser windows, active tabs, and deep contextual analytics per website (e.g. how many times GitHub was opened, average session duration, and active status).

### Technology / Library / Framework
Chrome Tabs API (`chrome.tabs.query`), Chrome Windows API (`chrome.windows.getAll`), FastAPI REST (`/api/v1/browser/state`, `/api/v1/intelligence/tabs`), Streamlit Live Feed UI.

### Why This Technology
- Non-blocking background service worker pings state updates.
- In-memory/DB aggregation calculates accurate per-domain tab intelligence without impacting browser performance.

### Alternatives Considered
- Polling DOM directly from content scripts.

### Why Not the Alternatives
- Content scripts cannot inspect other tabs or window boundaries.

### Trade-off
Slight increase in background network ping frequency (5s interval).

### Impact
`extension/background.js`, `backend/app/models/models.py`, `backend/app/services/intelligence_service.py`, `dashboard/app.py`

### Consequences
Comprehensive real-time browser visibility and per-website session intelligence.

### Implementation
Implemented in `backend/app/services/intelligence_service.py`, `backend/app/routes/browser.py`, and `dashboard/app.py`.
