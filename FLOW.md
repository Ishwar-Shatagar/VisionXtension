# File Responsibility Map

| File | Responsibility | Calls / Collaborators |
|---|---|---|
| `extension/background.js` | Chrome service worker, tab event listeners, state tracking | Backend API `/api/v1/activities` |
| `extension/popup.js` | Extension popup UI logic, toggle controls, status polling | Chrome Storage API, Background Worker |
| `extension/content.js` | Page DOM metadata extraction, sensitive form guards | `background.js` message passing |
| `backend/app/main.py` | FastAPI application composition, CORS, route registration | Router modules |
| `backend/app/config.py` | System environment variables and application settings | Pydantic Settings |
| `backend/app/db.py` | SQLAlchemy database engine setup and session creation | SQLite / PostgreSQL |
| `backend/app/models/models.py` | ORM table definitions (Activity, Session, AI, Privacy) | SQLAlchemy Base |
| `backend/app/schemas/schemas.py` | API request/response validation schemas | Pydantic BaseModel |
| `backend/app/routes/activities.py` | HTTP REST endpoints for activity tracking & analysis | `activity_service.py` |
| `backend/app/routes/sessions.py` | HTTP REST endpoints for session grouping & query | `session_service.py` |
| `backend/app/routes/insights.py` | HTTP REST endpoints for AI summaries & daily insights | `insight_service.py` |
| `backend/app/routes/privacy.py` | HTTP REST endpoints for user privacy preferences | `privacy/filter.py` |
| `backend/app/services/activity_service.py` | Core business logic for recording and classifying activity | Database + AI + Privacy Filter |
| `backend/app/services/session_service.py` | Contextual session detection and time-clustering | `ActivityEvent` ORM |
| `backend/app/services/insight_service.py` | Aggregates daily statistics and generates AI summaries | AI Provider + Analytics |
| `backend/app/ai/base.py` | Abstract AI provider interface contract | `MockAIProvider`, `RealAIProvider` |
| `backend/app/ai/mock_provider.py` | Rule-based offline context classification fallback | Base AIProvider |
| `backend/app/ai/real_provider.py` | Multimodal Vision LLM context analyzer | OpenAI / Vision API |
| `backend/app/ai/ocr.py` | Optical character recognition text extraction | EasyOCR engine |
| `backend/app/privacy/filter.py` | Domain blacklist check & sensitive data redaction | `extension/background.js` & `activity_service.py` |
| `backend/app/analytics/productivity.py` | Algorithmic productivity score computation | `statistics.py` |
| `backend/app/analytics/anomaly.py` | Deviation & unusual activity detection algorithm | Baseline statistics |
| `dashboard/app.py` | Streamlit navigation layout and entry point | Dashboard subcomponents & API Client |
| `dashboard/utils/api_client.py` | Python REST client communicating with FastAPI backend | `requests` library |

---

# Current Development

### Feature
Phase 2 Complete — Real-Time Browser Overview Panel, Tab History Intelligence Engine, and Live Activity Feed

### Entry Point
`backend/app/routes/browser.py`, `backend/app/services/intelligence_service.py`, `dashboard/app.py`, & `extension/background.js`

### Modified Files
- `Decision.md` (Added DEC-009)
- `FLOW.md`
- `README.md`
- `backend/app/models/models.py` (Added `LiveBrowserState`)
- `backend/app/schemas/schemas.py` (Added `BrowserStateResponse`, `TabIntelligenceItem`, `LiveFeedItem`)
- `backend/app/routes/browser.py` (Added `/browser/state`, `/intelligence/tabs`, `/activities/live-feed`)
- `backend/app/services/intelligence_service.py` (Added tab history intelligence & feed services)
- `extension/background.js` (Added `syncBrowserState()` tab/window state sync)
- `dashboard/app.py` (Added Real-Time Overview Panel, Tab History Intelligence View, Live Activity Feed)
- `dashboard/utils/api_client.py` (Added client methods)
- `backend/tests/test_intelligence.py` (Added 3 new test cases)

### Previous Flow
Initial Repository Setup (Empty Directory)

### New Flow
Chrome Extension (Manifest V3)
  ↓
FastAPI Backend (`backend/app/main.py`)
  ↓
Privacy Filter & AI Abstraction Layer (`backend/app/ai/`)
  ↓
SQLite / SQLAlchemy ORM Database (`backend/app/db.py`)
  ↓
Streamlit Dashboard (`dashboard/app.py`)

---

## FLOW-001 — Chrome Extension Startup

### Entry Point
`extension/background.js` (`chrome.runtime.onInstalled` / `chrome.runtime.onStartup`)

### Trigger
Browser launches or extension is loaded into Chrome.

### Execution Order
1. Browser loads `extension/manifest.json`
   ↓
2. Service Worker `extension/background.js` executes
   ↓
3. `chrome.storage.local.get(["monitoring_active", "privacy_mode", "visual_ai"])`
   ↓
4. Default state initialized: `monitoring_active: false` (OFF by default)
   ↓
5. Ping backend health check `GET /health`

### Function Calls
`initExtensionState()`
  calls → `chrome.storage.local.set()`
  calls → `checkBackendHealth()`

### Data Flow
Chrome Storage default settings dictionary loaded into memory.

### Files Involved
- `extension/manifest.json`
- `extension/background.js`

### Current Modification
Initial service worker skeleton setup.

### Failure Points
Backend unavailable on startup.

### Fallback
Log warning in service worker console, retry on user toggle action.

---

## FLOW-002 — User Starts Monitoring

### Entry Point
`extension/popup.js` (Click listener on `#start-btn`)

### Trigger
User explicitly clicks "START MONITORING" button in Chrome popup.

### Execution Order
1. User clicks `#start-btn` in `popup.html`
   ↓
2. `popup.js:toggleMonitoring()`
   ↓
3. `chrome.storage.local.set({ monitoring_active: true })`
   ↓
4. Message sent to `background.js`: `{ type: "START_MONITORING" }`
   ↓
5. `background.js:startTabTracking()` begins listening to active tabs

### Function Calls
`toggleMonitoring()`
  calls → `chrome.runtime.sendMessage()`
  calls → `background.js:onMessage()`

### Data Flow
State update payload: `{ monitoring_active: true }`.

### Files Involved
- `extension/popup.html`
- `extension/popup.js`
- `extension/background.js`

### Current Modification
Popup event handler implementation.

### Failure Points
Extension permissions not granted.

### Fallback
Display status warning in popup badge.

---

## FLOW-003 — User Stops Monitoring

### Entry Point
`extension/popup.js` (Click listener on `#stop-btn`)

### Trigger
User explicitly clicks "STOP MONITORING" in Chrome popup.

### Execution Order
1. User clicks `#stop-btn`
   ↓
2. `chrome.storage.local.set({ monitoring_active: false })`
   ↓
3. `background.js:stopTabTracking()` detaches tab switch listeners
   ↓
4. Active event timer closed and finalized

### Function Calls
`stopMonitoring()`
  calls → `background.js:closeCurrentInterval()`

### Data Flow
State update payload: `{ monitoring_active: false }`.

### Files Involved
- `extension/popup.js`
- `extension/background.js`

### Current Modification
Popup stop action execution.

### Failure Points
None.

### Fallback
Force immediate unregister of chromeListeners.

---

## FLOW-004 — Active Tab Changes

### Entry Point
`extension/background.js` (`chrome.tabs.onActivated`, `chrome.tabs.onUpdated`)

### Trigger
User switches to a different tab or navigates to a new URL.

### Execution Order
1. `chrome.tabs.onActivated` fires
   ↓
2. `background.js:handleTabChange(activeInfo)`
   ↓
3. Check `monitoring_active == true`
   ↓
4. Extract tab URL, Domain, Page Title
   ↓
5. `privacy_filter.is_excluded(domain)` check
   ↓
6. Finalize duration of previous tab interval
   ↓
7. Post activity record to Backend `POST /api/v1/activities`

### Function Calls
`handleTabChange()`
  calls → `getTabDetails()`
  calls → `privacyCheck()`
  calls → `sendActivityPayload()`

### Data Flow
```json
{
  "domain": "github.com",
  "url": "https://github.com/project",
   "title": "VisionXtension Repository",
  "start_time": "2026-08-14T23:50:00Z",
  "duration_seconds": 120
}
```

### Files Involved
- `extension/background.js`
- `extension/content.js`

### Current Modification
Tab listener interval handling.

### Failure Points
Tab URL is `chrome://` or protected browser page.

### Fallback
Ignore system browser internal tabs.

---

## FLOW-005 — Activity Record Creation

### Entry Point
`extension/background.js` (Event: `chrome.tabs.onActivated` / `chrome.tabs.onUpdated`)

### Trigger
User switches tab or changes URL while monitoring is active.

### Execution Order
1. `chrome.tabs.onActivated` listener fires
   ↓
2. `background.js:handleTabTransition(tab)`
   ↓
3. `background.js:sendActivityData(currentTabDetails, durationSeconds)`
   ↓
4. `HTTP POST /api/v1/activities`
   ↓
5. `backend/app/routes/activities.py:create_activity(payload, db)`
   ↓
6. `backend/app/services/activity_service.py:ActivityService.create_activity(db, payload)`
   ↓
7. `backend/app/privacy/filter.py:PrivacyFilter.is_domain_excluded(domain)`
   ↓
8. `backend/app/ai/vision.py:get_ai_provider().classify_activity()`
   ↓
9. SQLAlchemy `db.add(ActivityEvent)` & `db.commit()`
   ↓
10. Stored in SQLite database (`visionxtention.db`)
   ↓
11. Streamlit Dashboard `GET /api/v1/activities`
   ↓
12. `dashboard/app.py:render_overview_and_feed()` renders UI

### Function Calls
`create_activity()`
  calls → `privacy_filter.filter_activity()`
  calls → `activity_service.create()`
  calls → `ai_provider.classify_activity()`

### Data Flow
`ActivityCreate` Pydantic model → SQLAlchemy `ActivityEvent` database record.

### Files Involved
- `backend/app/routes/activities.py`
- `backend/app/services/activity_service.py`
- `backend/app/models/models.py`

### Current Modification
Activity creation service logic.

### Failure Points
Database connection failure or invalid payload format.

### Fallback
Return standard HTTP 422 / 500 error response with clear details.

---

## FLOW-006 — Duration Calculation

### Entry Point
`backend/app/services/activity_service.py:calculate_duration()`

### Trigger
Transition between active browser tabs or heartbeat check.

### Execution Order
1. `end_time` timestamp subtracted from `start_time` timestamp
   ↓
2. Verify sanity (`duration >= 1` second and `< 86400` seconds)
   ↓
3. Deduct detected idle intervals (if tab was inactive)
   ↓
4. Store net `duration_seconds` in activity record

### Function Calls
`calculate_duration(start, end, idle_time)`

### Data Flow
Start/End datetime objects → integer duration in seconds.

### Files Involved
- `backend/app/services/activity_service.py`

### Current Modification
Duration computation logic.

### Failure Points
Negative duration due to system clock drift.

### Fallback
Clamp duration to minimum 1 second.

---

## FLOW-007 — Privacy Filtering

### Entry Point
`backend/app/privacy/filter.py:PrivacyFilter.check()`

### Trigger
Prior to sending activity data or taking screenshot.

### Execution Order
1. Inspect URL domain against `excluded_domains` list
   ↓
2. Inspect URL parameters for sensitive tokens (`pass`, `token`, `auth`, `credit`)
   ↓
3. If sensitive: Redact URL, block screenshot capture, set `privacy_flag: true`

### Function Calls
`is_domain_excluded(domain)`
`sanitize_url(url)`

### Data Flow
Raw activity metadata → Privacy-sanitized payload.

### Files Involved
- `backend/app/privacy/filter.py`

### Current Modification
Privacy filter rule engine.

### Failure Points
Regex failure on novel domain syntax.

### Fallback
Default to redacting full query string if parsing fails.

---

## FLOW-008 — Screenshot Capture

### Entry Point
`extension/background.js:captureActiveTab()`

### Trigger
Configured Visual AI timer interval (e.g. every 30 seconds) when Visual AI & Screenshot capture are ON.

### Execution Order
1. Verify `visual_ai == true` & `privacy_mode == false` for domain
   ↓
2. `chrome.tabs.captureVisibleTab()` converts viewport to Base64 JPEG
   ↓
3. Send image payload to `POST /api/v1/activities/analyze`
   ↓
4. Backend receives base64 string in memory (never written to disk)

### Function Calls
`captureActiveTab()`
  calls → `chrome.tabs.captureVisibleTab()`
  calls → API client `postImage()`

### Data Flow
Active browser viewport → Base64 JPEG string → OpenCV memory byte array.

### Files Involved
- `extension/background.js`
- `backend/app/routes/activities.py`

### Current Modification
Tab screenshot capture dispatch.

### Failure Points
Tab minimized or browser viewport inactive.

### Fallback
Skip screenshot cycle, retain metadata tracking.

---

## FLOW-009 — OCR Processing

### Entry Point
`backend/app/ai/ocr.py:OCREngine.extract_text()`

### Trigger
`analyze_activity()` called with screenshot buffer.

### Execution Order
1. Image byte array converted via `OpenCV` to grayscale
   ↓
2. Contrast adjustment applied
   ↓
3. `EasyOCR.readtext(image_bytes)` extracts visible text blocks
   ↓
4. Concatenate words with confidence score > 0.4
   ↓
5. Discard raw image buffer

### Function Calls
`preprocess_image(bytes)`
  calls → `EasyOCR.readtext()`

### Data Flow
Image byte array → Extracted text string payload.

### Files Involved
- `backend/app/ai/ocr.py`
- `backend/app/ai/vision.py`

### Current Modification
OCR text extraction engine wrapper.

### Failure Points
Low-contrast image or non-standard font.

### Fallback
Return partial text string or empty text without raising unhandled exception.

---

## FLOW-010 — Visual AI Analysis

### Entry Point
`backend/app/ai/vision.py:VisualAIEngine.analyze()`

### Trigger
Backend receives screenshot + OCR text payload.

### Execution Order
1. Determine active provider (`MockAIProvider` vs `RealAIProvider`)
   ↓
2. Pass OCR text + Domain + Title + Image context to `ai_provider.analyze()`
   ↓
3. Compute visual activity category, confidence score, and contextual summary

### Function Calls
`ai_provider.analyze(context)`

### Data Flow
Visual + Text Context → `AIAnalysisResult` schema.

### Files Involved
- `backend/app/ai/base.py`
- `backend/app/ai/mock_provider.py`
- `backend/app/ai/real_provider.py`

### Current Modification
Visual AI abstraction dispatch.

### Failure Points
API rate limits or network connection drops.

### Fallback
Fallback seamlessly to `MockAIProvider` domain/title heuristic analysis.

---

## FLOW-011 — Activity Classification

### Entry Point
`backend/app/services/activity_service.py:classify()`

### Trigger
Activity record insertion or visual AI completion.

### Execution Order
1. Check multi-signal ranking:
   - Visual AI category (weight 0.45)
   - OCR keyword matching (weight 0.25)
   - Domain rule matching (weight 0.20)
   - Title heuristic matching (weight 0.10)
   ↓
2. Map to primary category: Programming, Education, Research, Communication, Entertainment, Social Media, Shopping, Productivity, News, Video Meeting, General, Unknown
   ↓
3. Update `ActivityEvent.category` column

### Function Calls
`classify_activity(domain, title, ocr_text, ai_category)`

### Data Flow
Multi-source signals → Standardized `ActivityCategory` enum string.

### Files Involved
- `backend/app/services/activity_service.py`

### Current Modification
Classification scoring algorithm.

### Failure Points
Unrecognized obscure domain without OCR text.

### Fallback
Classify as `General` or `Unknown`.

---

## FLOW-012 — Session Detection

### Entry Point
`backend/app/services/session_service.py:detect_sessions()`

### Trigger
Periodic background worker or Dashboard session view load.

### Execution Order
1. Query unassigned `ActivityEvent` records chronologically
   ↓
2. Cluster events if time gap between events < 15 minutes AND categories/domains are related
   ↓
3. Create `BrowserSession` record with start_time, end_time, total_duration, primary_category
   ↓
4. Assign `session_id` foreign key to clustered activities

### Function Calls
`group_activities_into_sessions(activities)`

### Data Flow
List of `ActivityEvent` records → Grouped `BrowserSession` records.

### Files Involved
- `backend/app/services/session_service.py`
- `backend/app/models/models.py`

### Current Modification
Session clustering logic.

### Failure Points
Single activity spanning very long periods (e.g. tab left open overnight).

### Fallback
Split session at 2-hour maximum boundary.

---

## FLOW-013 — Database Storage

### Entry Point
`backend/app/db.py:get_db()`

### Trigger
Any service operation requiring DB read/write.

### Execution Order
1. FastAPI dependency injects SQLAlchemy `Session`
   ↓
2. Execute query / insert model
   ↓
3. `db.commit()` on success, `db.rollback()` on error
   ↓
4. Session closed automatically via context manager

### Function Calls
`db.add()`
`db.commit()`
`db.refresh()`

### Data Flow
ORM Instance → SQLite/Postgres DB table row.

### Files Involved
- `backend/app/db.py`
- `backend/app/models/models.py`

### Current Modification
Database session lifecycle.

### Failure Points
Database locked (SQLite concurrency).

### Fallback
Retry operation with backoff timeout.

---

## FLOW-014 — Dashboard Loading

### Entry Point
`dashboard/app.py:main()`

### Trigger
User opens Streamlit web UI (`http://localhost:8501`).

### Execution Order
1. `app.py` loads page layout, custom CSS, and sidebar navigation
   ↓
2. Fetch current status & metrics from backend via `api_client.py`
   ↓
3. Render selected page: Overview, Activity, Sessions, Analytics, AI Insights, Privacy, Settings

### Function Calls
`render_sidebar()`
`render_overview_page()`

### Data Flow
Backend REST JSON response → Streamlit UI components.

### Files Involved
- `dashboard/app.py`
- `dashboard/utils/api_client.py`

### Current Modification
Streamlit layout assembly.

### Failure Points
Backend API offline.

### Fallback
Display connection error banner with retry button.

---

## FLOW-015 — Graph Generation

### Entry Point
`dashboard/charts/` modules (`timeline.py`, `distribution.py`, `heatmap.py`)

### Trigger
Dashboard page render.

### Execution Order
1. Pandas DataFrame constructed from backend activity statistics JSON
   ↓
2. Plotly figure created with standard dark/modern VisionXtension theme
   ↓
3. `st.plotly_chart(fig, use_container_width=True)` renders chart

### Function Calls
`create_category_pie_chart(df)`
`create_productivity_timeline(df)`
`create_activity_heatmap(df)`

### Data Flow
Pandas DataFrame → Plotly JSON Figure → Streamlit DOM element.

### Files Involved
- `dashboard/charts/timeline.py`
- `dashboard/charts/distribution.py`

### Current Modification
Plotly visual chart builders.

### Failure Points
Empty dataset returned for requested date range.

### Fallback
Display friendly empty state message ("No browser activity recorded for this period").

---

## FLOW-016 — AI Insight Generation

### Entry Point
`backend/app/routes/insights.py:get_insights()`

### Trigger
User requests AI Insights page on dashboard or daily report generation.

### Execution Order
1. Aggregate day's top categories, longest session, and productivity metrics
   ↓
2. Pass summary stats to `insight_service.generate_daily_summary()`
   ↓
3. `AIProvider.summarize_session()` generates natural language summary
   ↓
4. Return structured insight report to dashboard

### Function Calls
`generate_daily_summary(date)`
  calls → `ai_provider.summarize_session()`

### Data Flow
Activity statistical summary → AI Insight report string.

### Files Involved
- `backend/app/routes/insights.py`
- `backend/app/services/insight_service.py`

### Current Modification
Insight synthesis service.

### Failure Points
Insufficient data (< 5 minutes activity).

### Fallback
Return standard base insight ("Insufficient activity recorded today to generate AI summary").

---

## FLOW-017 — Productivity Score Calculation

### Entry Point
`backend/app/analytics/productivity.py:calculate_productivity_score()`

### Trigger
Daily statistics update or analytics page load.

### Execution Order
1. Assign baseline weight per category:
   - Programming/Education (+1.0)
   - Research/Productivity (+0.8)
   - Communication/News (+0.5)
   - Entertainment/Social (-0.6)
   - Shopping (-0.4)
   ↓
2. Compute time-weighted category sum
   ↓
3. Apply focus penalty for context switching (> 10 tab changes/hour)
   ↓
4. Normalize score to 0–100 scale

### Function Calls
`calculate_productivity_score(activities)`

### Data Flow
Activity records list → Integer productivity score (0..100) + breakdown dict.

### Files Involved
- `backend/app/analytics/productivity.py`

### Current Modification
Productivity scoring formula.

### Failure Points
Division by zero on zero duration.

### Fallback
Return score of 0 with neutral state.

---

## FLOW-018 — Anomaly Detection

### Entry Point
`backend/app/analytics/anomaly.py:detect_anomalies()`

### Trigger
Daily summary analysis run.

### Execution Order
1. Calculate 7-day rolling mean and standard deviation for each category duration
   ↓
2. Compare today's category duration against baseline
   ↓
3. If today's duration > baseline + 2 * std_dev, flag anomalous activity
   ↓
4. Generate warning notification detail

### Function Calls
`detect_anomalies(today_stats, historical_stats)`

### Data Flow
Daily time series array → List of anomaly alerts.

### Files Involved
- `backend/app/analytics/anomaly.py`

### Current Modification
Statistical z-score anomaly calculation.

### Failure Points
Less than 3 days of historical data available.

### Fallback
Skip anomaly calculation until baseline window is populated.

---

## FLOW-019 — Alert Generation

### Entry Point
`backend/app/services/alert_service.py:create_alert()`

### Trigger
Focus Mode breach, anomaly detection, or long entertainment session threshold exceeded.

### Execution Order
1. Condition trigger met (e.g. > 45 mins continuous entertainment during Focus Mode)
   ↓
2. Create `Alert` database entry with severity (`INFO`, `WARNING`, `CRITICAL`)
   ↓
3. Return alert payload to Dashboard / Extension popup

### Function Calls
`trigger_alert(user_id, alert_type, message)`

### Data Flow
Trigger event → Database `Alert` model instance.

### Files Involved
- `backend/app/models/models.py`
- `backend/app/routes/activities.py`

### Current Modification
Alert notification pipeline.

### Failure Points
Alert muted by user settings.

### Fallback
Check `PrivacySettings.alerts_enabled` before logging.

---

## FLOW-020 — Activity Deletion

### Entry Point
`backend/app/routes/activities.py:delete_activities()`

### Trigger
User selects "Delete All Activity" or date range deletion in Privacy Center.

### Execution Order
1. User confirms deletion in Dashboard Privacy Center
   ↓
2. `DELETE /api/v1/activities?start_date=...&end_date=...`
   ↓
3. `activity_service.delete_range(db, start, end)` executes cascade delete
   ↓
4. Associated `AIAnalysis` and `BrowserSession` references deleted
   ↓
5. Return deletion count confirmation

### Function Calls
`delete_activities()`
  calls → `db.query(ActivityEvent).delete()`

### Data Flow
Date range query parameters → Database rows removed.

### Files Involved
- `backend/app/routes/activities.py`
- `backend/app/privacy/filter.py`

### Current Modification
Data purge handler.

### Failure Points
Transaction failure during cascade delete.

### Fallback
Execute atomic rollback and return HTTP 500 error.
