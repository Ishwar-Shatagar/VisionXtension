# VisionXtension

A browser extension that tracks your browsing activity in real time and shows you exactly how you spend your time online through an interactive analytics dashboard.

## About

VisionXtension answers a simple question: **How are you spending time in the browser?**

It monitors active tabs, records website visits with timestamps and duration, and displays everything in an easy-to-understand dashboard. Perfect for productivity tracking, understanding browsing habits, and analyzing work patterns.

**Key capabilities:**
- Real-time browser activity tracking
- Automatic session grouping
- AI-based website categorization (optional)
- Privacy controls and domain exclusions
- Local data storage (no cloud required)

## Features

- ✅ Real-time tab tracking and duration monitoring
- ✅ Active, open, and background tab detection
- ✅ Website history with time breakdowns
- ✅ Session grouping (15-minute gap detection)
- ✅ Live activity feed
- ✅ Analytics dashboard with charts
- ✅ AI categorization (optional)
- ✅ Privacy controls and domain filters
- ✅ Local SQLite storage

## How It Works

```
Browser → Chrome Extension → Activity Events → FastAPI Backend → SQLite DB → Streamlit Dashboard
```

1. **Extension listens** to tab changes via Chrome APIs
2. **Records activity** - domain, title, URL, duration
3. **Sends to backend** - FastAPI processes and stores data
4. **Dashboard displays** - Real-time analytics and summaries
5. **Optional AI** - Categorizes websites and summarizes sessions

**Example:** When you switch from YouTube → GitHub → LinkedIn, each tab's duration is recorded automatically.

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Language | Python | Backend, analytics, AI processing |
| Frontend | Streamlit | Analytics dashboard |
| Backend | FastAPI | REST API for activity tracking |
| Database | SQLite + SQLAlchemy | Local data persistence |
| Extension | Chrome Manifest V3 + JS | Browser tab monitoring |
| AI | OpenAI / Google Gemini | Website categorization (optional) |
| Data Processing | Pandas + Plotly | Analytics and visualization |

**Why these choices?**
- Python keeps the entire stack simple (backend, analytics, AI in one language)
- FastAPI provides lightweight REST endpoints with easy validation
- SQLite avoids database setup friction for local tracking
- Streamlit gives a fast analytics dashboard without heavy frontend code
- Chrome extension monitors browser events with native APIs

## Architecture Overview

```
User Browser
    ↓
Chrome Extension (Manifest V3)
    ↓
Activity Events (tab changes)
    ↓
FastAPI Backend (/api/v1/*)
    ↓
SQLite Database
    ↓
Streamlit Dashboard
    ↓
Optional AI Insights
```

### Frontend (Streamlit Dashboard)
- Live browser status and active tab
- Time breakdown by website
- Activity history and charts
- Session summaries
- Privacy controls

### Backend (FastAPI)
- Receives activity data from extension
- Stores in SQLite via SQLAlchemy
- Exposes endpoints: `/api/v1/activities`, `/api/v1/sessions`, `/api/v1/statistics`, `/api/v1/insights`
- Handles privacy filtering

### Database (SQLite)
- `ActivityEvent` - individual page visits
- `BrowserSession` - grouped activities
- `PrivacySettings` - domain exclusions
- `AIAnalysis` - categorization results

### Browser Extension (Chrome)
- Listens to `chrome.tabs.onActivated` and `chrome.tabs.onUpdated`
- Records domain, title, URL, duration
- Sends JSON to backend
- Queues events locally if offline

### AI (Optional)
- Supports: `none`, `mock`, `gemini`, `openai`
- Classifies websites into categories
- Summarizes sessions
- Analyzes screenshots (if enabled)

## Project Structure

```
VisionXtension/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app
│   │   ├── config.py         # Environment config
│   │   ├── db.py             # Database setup
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Request/response schemas
│   │   ├── routes/           # API endpoints
│   │   ├── services/         # Business logic
│   │   ├── ai/               # AI providers
│   │   ├── analytics/        # Analytics logic
│   │   ├── privacy/          # Privacy filtering
│   │   └── tests/            # Unit tests
│   └── requirements.txt
├── dashboard/
│   ├── app.py                # Streamlit app
│   ├── charts/               # Chart components
│   └── utils/                # API client
├── extension/                # Chrome extension
│   ├── manifest.json
│   ├── background.js         # Service worker
│   ├── popup.js
│   ├── content.js
│   └── styles.css
├── README.md
├── requirements.txt
└── .env.example
```

## Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/Ishwar-Shatagar/VisionXtension.git
cd VisionXtension
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows
# or: source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 2. Create `.env` file
```env
AI_PROVIDER=none
HOST=127.0.0.1
PORT=8000
DATABASE_URL=sqlite:///./visionxtension.db
```

### 3. Start Backend
```bash
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Start Dashboard (new terminal)
```bash
streamlit run dashboard/app.py
```

### 5. Load Chrome Extension
- Go to `chrome://extensions`
- Enable Developer mode
- Click "Load unpacked"
- Select the `extension` folder

✅ Done! Open http://localhost:8501 for the dashboard.

## Configuration

### Environment Variables

Key settings in `backend/app/config.py`:

| Variable | Default | Notes |
|----------|---------|-------|
| `AI_PROVIDER` | `none` | Options: `none`, `mock`, `gemini`, `openai` |
| `HOST` | `127.0.0.1` | Backend server host |
| `PORT` | `8000` | Backend server port |
| `DATABASE_URL` | `sqlite:///./visionxtension.db` | Database connection |
| `OPENAI_API_KEY` | - | Required if using OpenAI |
| `GEMINI_API_KEY` | - | Required if using Gemini |
| `DEFAULT_PRIVACY_MODE` | `false` | Enable privacy by default |
| `DEFAULT_MONITORING` | `true` | Start monitoring on launch |
| `EXCLUDED_DOMAINS_DEFAULT` | - | Comma-separated domains to exclude |

⚠️ **Never commit real API keys to GitHub. Use `.env` file or secure secret manager.**

## Privacy & Security

✅ **Privacy-First Design:**
- All data stored locally (SQLite) — no cloud sync
- Domain exclusion filters for sensitive sites
- Privacy mode to disable tracking temporarily
- Screenshot capture is optional and off by default
- Automatic filtering of flagged domains

🔒 **Built-in Protections:**
- Banking, login, and payment sites excluded by default
- No keystrokes or form data captured
- Visual AI is optional and user-controlled
- Activity data stored only on your machine

## Limitations

- Chrome browser only (currently)
- Local SQLite storage (good for individual use, not multi-user)
- 15-minute session gap heuristic (simple but not ML-based)
- AI requires external API keys (optional)
- No cross-device sync

## Future Improvements

- Firefox and Safari support
- Cloud sync for multi-device tracking
- ML-based session segmentation
- CSV/PDF report export
- Advanced privacy analytics
- User authentication for multi-user setups
- Automated productivity scoring

## Author

**Ishwar Shatagar**

VisionXtension makes browser time tracking simple and actionable. Track what matters, understand your habits, improve your focus.

---

📊 **Start tracking today** — Clone the repo and run the quick start guide above.

📝 **Questions?** Open an issue on GitHub.

⭐ **Like it?** Star the repo!
