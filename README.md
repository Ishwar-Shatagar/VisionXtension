# VisionXtension

VisionXtension is a browser extension and analytics system that tracks browsing activity, monitors tab changes, and presents website usage through a live dashboard with insights and privacy controls.

## About VisionXtension

VisionXtension is a practical project built to answer a simple question: how are you spending time in the browser, and what does that activity look like over time?

The system watches browser tabs in real time, records the active site, how long it stayed open, and how the user moves between websites. It then stores that information in a local backend database and shows summaries in a dashboard. This makes it useful for understanding personal browsing patterns, work sessions, time usage, and website habits without needing to manually log anything.

The project solves a real problem: most people do not have a clear view of how their time is distributed across websites. Developers, students, and professionals often switch between tools, documents, communication apps, and entertainment sites without realizing where time is actually going. VisionXtension gives that visibility in a simple and structured way.

What makes it useful is that it combines three things:

- browser activity tracking in real time
- data storage and session grouping
- a dashboard that turns raw tab events into understandable summaries

It is especially useful for personal productivity tracking, study routines, work-time analysis, and understanding browser habits.

## Key Features

These are the features that are actually present in the project:

- Real-time browser activity tracking
- Active tab detection
- Open and background tab tracking
- Tab switching detection
- Time tracking per website and per tab
- Start time and end time tracking
- Session clustering and grouping
- Website history recording
- Live activity feed
- Analytics and usage summaries
- AI-based categorization and session insights
- Privacy filtering and domain exclusions
- Monitoring and visual AI toggles in settings
- Browser state syncing to the backend

## How VisionXtension Works

The system works in layers, from the browser to the dashboard:

Browser
↓
VisionXtension Browser Extension
↓
Browser Tab Events
↓
Activity Tracking
↓
Backend/API
↓
Database
↓
Dashboard
↓
AI Insights (optional)

Here is what each layer does:

- Browser: The user is browsing normally in Chrome.
- VisionXtension Browser Extension: The extension runs as a Manifest V3 background service worker and listens to browser tab changes.
- Browser Tab Events: The extension watches tab activation and updates, and tracks which site is currently active.
- Activity Tracking: When a tab is active, the extension records the domain, title, URL, and duration before switching to a new tab.
- Backend/API: A FastAPI server receives the recorded activity and browser state updates.
- Database: The backend stores data in SQLite using SQLAlchemy models and records activity history, sessions, and privacy settings.
- Dashboard: A Streamlit app reads the backend data and visualizes it with charts and summaries.
- AI Insights: If configured, the app can classify browsing categories, summarize sessions, and process screenshots with AI providers.

## Real-Time Working

This is how the tracking works in practice:

User opens YouTube
↓
Timer starts

User switches to GitHub
↓
YouTube timer stops
↓
GitHub timer starts

User switches to LinkedIn
↓
GitHub timer stops
↓
LinkedIn timer starts

The extension detects these changes through Chrome events such as `chrome.tabs.onActivated` and `chrome.tabs.onUpdated`. When the active tab changes, it finalizes the previous page timing and starts a timer for the new page.

The extension sends a payload containing:

- domain
- title
- URL
- duration in seconds
- optional screenshot data

The backend receives the payload and saves it as an activity event. The dashboard then reads the stored data and shows live activity updates, total time spent, categories, and session summaries.

## Website History

A website's history is built from recorded activity events. Each time a tab remains active for a while, the extension records a new activity entry with the website, the page title, the start time, the end time, and the total duration.

Example:

YouTube
10:00 AM → 10:10 AM = 10 minutes
10:45 AM → 11:00 AM = 15 minutes

Total = 25 minutes

The backend stores this data in the `ActivityEvent` table. Each row contains:

- timestamp
- domain
- URL
- title
- category
- duration_seconds
- session_id
- ai_summary
- privacy_flagged

This allows the system to answer questions like:

- How much time did I spend on YouTube today?
- When did I visit GitHub?
- Which websites were active in the last session?
- How long was my browsing session?

The project also groups related activity into sessions using a gap threshold. In `SessionService`, a session is created when events are close in time and the time gap is within a 15-minute window.

## Tech Stack

| Layer | Technology | Why I Used It |
|-------|------------|---------------|
| Language | Python | The project does browser activity analysis, backend APIs, database logic, and AI processing in a single language. |
| Frontend | Streamlit | It provides a fast dashboard for analytics and controls without needing a heavy frontend framework. |
| Backend | FastAPI | It exposes the API for browser events, statistics, sessions, privacy settings, and AI processing. |
| Database | SQLite + SQLAlchemy | It keeps the system simple for local tracking and persistence, while still using ORM models. |
| Browser Extension | Chrome Manifest V3 + JavaScript | It can listen to browser tab events, monitor active tabs, and send activity data to the backend. |
| API | REST API over HTTP | The extension and dashboard communicate with the backend using JSON requests. |
| AI | OpenAI API, Google Gemini API, optional mock/fallback providers | AI is used to classify browsing categories, summarize sessions, and optionally analyze screenshots. |
| Python Libraries | SQLAlchemy, Pydantic, Requests, Pillow, OpenCV, EasyOCR, PyTorch, TorchVision | These libraries support the backend, vision processing, OCR, and AI integration. |
| Charts/Analytics | Plotly + Pandas | They help the dashboard display time trends, category distributions, and activity summaries clearly. |

## Technology Explanation

Python is used for the backend, analytics, database handling, and AI orchestration. It fits this project well because the system processes browser events, calculates time usage, groups sessions, and interacts with AI APIs in a clean, readable way.

FastAPI is the main backend framework. It powers the API endpoints that receive activity data from the Chrome extension and return summaries, browser state, insights, privacy settings, and session information to the dashboard. It is also useful here because the project needs lightweight HTTP routes and easy request validation.

SQLAlchemy is used to define the database models and handle database access. It gives structure to the app by mapping classes like `ActivityEvent`, `BrowserSession`, `PrivacySettings`, and `LiveBrowserState` to database tables.

SQLite is the actual database in this project. It is a good fit for local tracking, testing, and development. The app stores browser data in a local file-based database rather than requiring a separate service setup.

Streamlit is the dashboard frontend. It is used to load data from the backend and display metrics, charts, activity tables, and status panels. This is a practical choice for a prototype and internal analytics dashboard because it is simple to build and maintain in Python.

Pandas and Plotly are used in the dashboard for analytics and visual representation. They help transform raw activity records into charts, category summaries, and time-based visual insights.

The Chrome extension is the monitoring layer. It runs in the browser as a background service worker and listens to tab change events. It uses Chrome APIs such as `chrome.tabs`, `chrome.storage`, and `chrome.windows` to monitor active pages and send data to the backend.

The REST API is the communication layer between the browser extension and the dashboard. The extension sends JSON payloads to FastAPI endpoints, and the dashboard fetches JSON data from the same backend to display live information.

AI is optional in this project. The system supports `none`, `mock`, `gemini`, and `openai` providers through the `AI_PROVIDER` setting. The actual AI logic classifies websites into categories such as Programming, Education, Entertainment, Social Media, and Productivity. It can also summarize sessions and analyze screenshots when screenshot features are enabled.

Pillow, OpenCV, EasyOCR, PyTorch, and TorchVision appear in the backend dependencies and are part of the visual analysis pipeline. They support image preprocessing and OCR-based interpretation when a screenshot is captured and analyzed.

## Frontend

The frontend in this project is the Streamlit dashboard under the `dashboard` folder.

What the frontend shows:

- live browser status
- current active tab
- open tabs and background tabs
- time spent breakdowns
- activity history
- category distribution charts
- daily and weekly summaries
- session information
- AI insights and privacy controls

How it gets data:

The dashboard uses `dashboard/utils/api_client.py`, which calls the FastAPI backend with `requests` to fetch data from endpoints such as:

- `/health`
- `/api/v1/activities`
- `/api/v1/sessions`
- `/api/v1/statistics/daily`
- `/api/v1/statistics/weekly`
- `/api/v1/insights`
- `/api/v1/privacy`
- `/api/v1/browser/state`

Why this was selected:

Streamlit gives a fast way to build a clean analytics view without creating a large JavaScript frontend. For a browser-tracking project like this, it helps keep the project focused on data collection and analysis rather than UI complexity.

## Backend

The backend is built with FastAPI and lives in `backend/app`.

The main app is created in `backend/app/main.py`. It initializes the database, loads API routers, and configures CORS so the browser extension and dashboard can communicate with it.

The backend includes these route groups:

- activities
- sessions
- statistics
- insights
- privacy
- browser state

The extension communicates with the backend through HTTP requests. For example:

- activity data is sent to `/api/v1/activities`
- browser state is sent to `/api/v1/browser/state`
- the dashboard fetches data from the same APIs

This is a simple and practical architecture for a local tracking project: the browser sends events, the backend stores them, and the dashboard reads the stored data.

## Database

The actual database used by this project is SQLite.

The database layer is set up in `backend/app/db.py` with SQLAlchemy. The metadata models are defined in `backend/app/models/models.py`.

The project stores:

- website activity records
- browser sessions
- AI analysis information
- privacy settings
- live browser state
- daily statistics
- alerts

Examples of stored entities include:

- `ActivityEvent`
- `BrowserSession`
- `AIAnalysis`
- `PrivacySettings`
- `LiveBrowserState`
- `DailyStatistics`

This is enough to support:

- activity history
- website usage totals
- session grouping
- current open tabs and active tab tracking
- privacy control state
- analytics summaries

SQLite was chosen because this is a local monitoring system and it avoids database setup friction during development and local testing.

## Browser Extension

The browser extension is the monitoring component of the system. The actual extension files are under `extension/`.

Important details from the project:

- `manifest.json` uses Chrome Manifest V3
- permissions include `storage`, `activeTab`, `tabs`, and `scripting`
- background logic is implemented in `extension/background.js`
- popup logic is handled by `extension/popup.js`
- a content script is present in `content.js`

The extension uses browser APIs such as:

- `chrome.tabs.query()`
- `chrome.tabs.onActivated`
- `chrome.tabs.onUpdated`
- `chrome.windows.getAll()`
- `chrome.storage.local`

How it works:

1. The service worker starts and checks backend health.
2. When monitoring is enabled, it listens to active tab changes.
3. It records the previous tab's duration and starts timing for the new tab.
4. It sends activity data to the FastAPI backend as JSON.
5. If the backend is offline, it queues the events in `chrome.storage.local` and retries later.

The extension is also responsible for the local settings that control monitoring, privacy mode, and optional visual AI behavior.

## AI

AI is present but optional in this project.

The actual configuration is controlled by the `AI_PROVIDER` setting in `backend/app/config.py`. The supported values are:

- `none`
- `mock`
- `gemini`
- `openai`

The project includes:

- `backend/app/ai/real_provider.py` for OpenAI API calls
- `backend/app/ai/gemini_provider.py` for Google Gemini REST calls
- `backend/app/ai/mock_provider.py` for offline rule-based classification
- `backend/app/ai/none_provider.py` for zero-AI/no AI mode

What AI does:

- classifies websites into categories like Programming, Entertainment, Education, Social Media, and Productivity
- summarizes browsing sessions
- can process screenshot data for visual context
- adds context to activity records and analytics

Why AI is used:

The goal is not only to detect time spent on a website, but also to understand what kind of activity it was. A user may be on YouTube for study videos, entertainment, or work-related research; the app can categorize these patterns more intelligently than a raw domain-only system.

If AI is unavailable:

- the app falls back to a mock provider or simple rule-based domain detection
- it does not crash the app
- it continues recording activity and dashboard data without the AI layer

This is clearly supported in the backend logic.

## Architecture

User
↓
Browser
↓
VisionXtension Extension
↓
Activity Tracking
↓
Backend/API
↓
Database
↓
Dashboard
↓
AI Insights

This architecture keeps the project simple and focused:

- the browser extension captures data
- the backend stores and organizes it
- the dashboard shows the results
- AI adds extra context when configured

## Project Structure

```text
VisualXtension/
├── README.md
├── LICENSE
├── requirements.txt
├── DEBUG_REPORT.md
├── Decision.md
├── Decisions.md
├── FLOW.md
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       ├── db.py
│       ├── main.py
│       ├── ai/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── gemini_provider.py
│       │   ├── mock_provider.py
│       │   ├── none_provider.py
│       │   ├── real_provider.py
│       │   ├── ocr.py
│       │   └── vision.py
│       ├── analytics/
│       │   ├── __init__.py
│       │   ├── anomaly.py
│       │   └── productivity.py
│       ├── models/
│       │   ├── __init__.py
│       │   └── models.py
│       ├── privacy/
│       │   ├── __init__.py
│       │   └── filter.py
│       ├── routes/
│       │   ├── __init__.py
│       │   ├── activities.py
│       │   ├── browser.py
│       │   ├── insights.py
│       │   ├── privacy.py
│       │   ├── sessions.py
│       │   └── statistics.py
│       ├── schemas/
│       │   ├── __init__.py
│       │   └── schemas.py
│       ├── services/
│       │   ├── activity_service.py
│       │   ├── insight_service.py
│       │   ├── intelligence_service.py
│       │   └── session_service.py
│       └── tests/
│           ├── __init__.py
│           ├── test_activities.py
│           ├── test_ai_provider.py
│           ├── test_analytics.py
│           ├── test_e2e_pipeline.py
│           ├── test_gemini_provider.py
│           ├── test_intelligence.py
│           └── test_privacy.py
├── dashboard/
│   ├── app.py
│   ├── charts/
│   │   ├── __init__.py
│   │   ├── distribution.py
│   │   └── timeline.py
│   └── utils/
│       ├── __init__.py
│       └── api_client.py
└── extension/
    ├── background.js
    ├── content.js
    ├── manifest.json
    ├── popup.html
    ├── popup.js
    ├── styles.css
    └── icons/
```

## Installation & Setup

Follow the steps below to run the project in a local environment.

1. Clone the repository

```bash
git clone https://github.com/Ishwar-Shatagar/VisionXtension.git
cd VisionXtension
```

2. Create and activate a virtual environment

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies

```bash
pip install -r requirements.txt
```

4. Create an environment file

Create a `.env` file in the project root. The settings loader in `backend/app/config.py` reads `.env` values.

Example:

```env
AI_PROVIDER=none
HOST=127.0.0.1
PORT=8000
DATABASE_URL=sqlite:///./visionxtention.db
```

5. Start the backend

```bash
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

6. Start the dashboard

```bash
streamlit run dashboard/app.py
```

7. Load the browser extension

- Open Chrome and go to `chrome://extensions`
- Turn on Developer mode
- Click Load unpacked
- Select the `extension` folder inside the project

The extension will call the backend at `http://127.0.0.1:8000`.

## Environment Variables

The project uses environment variables defined in `backend/app/config.py`.

These are the main ones:

- `PROJECT_NAME` — project name
- `API_V1_PREFIX` — default API prefix
- `ENVIRONMENT` — runtime mode
- `DEBUG` — debug toggle
- `HOST` — backend host
- `PORT` — backend port
- `CORS_ORIGINS` — allowed origins
- `DATABASE_URL` — SQLite or PostgreSQL connection string
- `AI_PROVIDER` — one of `none`, `mock`, `gemini`, or `openai`
- `OPENAI_API_KEY` — OpenAI key if OpenAI is enabled
- `OPENAI_MODEL` — OpenAI model name
- `GEMINI_API_KEY` — Gemini key if Gemini is enabled
- `GEMINI_MODEL` — Gemini model name
- `VISUAL_AI_INTERVAL_SECONDS` — screenshot analysis interval
- `ENABLE_SCREENSHOT_STORAGE` — screenshot persistence toggle
- `MAX_SCREENSHOT_RETENTION_DAYS` — retention period for screenshots
- `DEFAULT_PRIVACY_MODE` — default privacy flag
- `DEFAULT_MONITORING` — default monitoring state
- `EXCLUDED_DOMAINS_DEFAULT` — sensitive domains to avoid tracking

Never expose real API keys in the repository or public GitHub files. Keep them in a local `.env` file or a secure secret manager.

## Privacy

Privacy is a real part of this project, not an afterthought.

The extension and backend handle browser activity data such as:

- active website domains
- page titles
- URLs
- timestamps
- durations
- tab activity
- browser state snapshots

The system also includes a privacy layer that can:

- exclude sensitive domains
- block or filter certain domains
- run in privacy mode
- disable screenshot capture by default
- skip visual analysis when privacy settings are restrictive

The default config includes protected domains such as banking, login portals, and payment-related services in `EXCLUDED_DOMAINS_DEFAULT`.

The project should not collect more than needed. It is designed to avoid recording sensitive content unless the user explicitly enables visual AI features. In practice, the code keeps screenshot capture optional and privacy-flagged data filtered before storing or exposing it in summaries.

## Limitations

The current implementation has a few real limitations:

- It tracks browser activity, not full computer usage outside the browser.
- It focuses on Chrome-based browser events and browser tab changes.
- AI classification depends on provider configuration and can fall back to rule-based logic.
- Session grouping is based on a simple 15-minute gap heuristic, not a full behavioral model.
- The database is local SQLite, so it is suitable for development and personal tracking rather than large multi-user systems.
- Screenshot-based visual AI is optional and off by default in the project settings.

## Future Improvements

These are realistic improvements that could be added later, but are not the current main feature set:

- smarter session segmentation using activity patterns
- export to CSV or PDF reports
- stronger dashboard filters by date, domain, and category
- richer productivity scoring and anomaly detection
- better cross-device or cloud syncing
- more advanced privacy controls and redaction
- a better user authentication layer for multi-user tracking
- additional browser support beyond Chrome

## Author

**Ishwar Shatagar**

VisionXtension is a practical browser activity tracking project built to make time usage easier to understand. It combines browser monitoring, backend storage, analytics, and optional AI to turn everyday browsing into a clear picture of how time is spent online.
