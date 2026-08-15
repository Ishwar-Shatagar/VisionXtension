# VisionXtension

**VisionXtension: An AI-Powered Visual Browser Activity Understanding, Monitoring and Analytics System**

VisionXtension is a consent-based Chrome extension and Python-powered visual analytics platform. It goes beyond simple browser-history tracking by understanding the **visual context** and **intent** of user activity using browser metadata, OCR (Optical Character Recognition), and Visual AI.

---

## 🌟 Key Innovations & Privacy Principles

- **Context-First Understanding**: Does not merely record URLs, but understands *what* you are doing (e.g. distinguishing Python tutorials on YouTube from gaming videos).
- **Strict Opt-In Privacy**: Monitoring and Visual AI are **OFF by default**. The user explicitly enables monitoring.
- **Pre-Capture Filtering**: Sensitive banking, private mail, and auth domains are automatically filtered *before* screen analysis.
- **In-Memory Visual Pipeline**: Screenshots are analyzed in-memory and discarded by default (never saved to disk without explicit permission).
- **Multi-Modal AI Abstraction**: Runs out-of-the-box with zero setup using `MockAIProvider` and seamlessly connects to GPT-4o / Vision APIs when configured.

---

## 🏗️ Architecture

```text
Chrome Browser
      ↓
VisionXtension Chrome Extension (Manifest V3)
      ↓
Browser Activity Collection (Tab Events / Metadata)
      ↓
Privacy Filter (Pre-Capture Domain Exclusion)
      ↓
Optional Screenshot Capture (Configurable 15–30s interval)
      ↓
OCR (EasyOCR) / Visual AI (Provider Abstraction)
      ↓
Activity Classification (12 Context Categories)
      ↓
Session Detection (Contextual Clustering)
      ↓
SQLAlchemy Database (SQLite local / PostgreSQL target)
      ↓
Analytics Engine (Productivity Scoring & Anomaly Detection)
      ↓
AI Insights (Daily / Weekly Summaries)
      ↓
Streamlit Dashboard (Plotly Visualizations & Privacy Center)
```

---

## 📁 Repository Structure

```text
VisionXtension/
│
├── Decision.md               # Engineering decisions & architectural rationale (DEC-XXX)
├── FLOW.md                   # Execution flow specifications & call sequences (FLOW-XXX)
├── README.md                 # Project documentation
├── LICENSE                   # MIT License
├── .env.example              # Sample configuration settings
├── .gitignore                # Git exclusions
│
├── extension/                # Chrome Extension (Manifest V3)
│   ├── manifest.json
│   ├── background.js         # Service Worker
│   ├── content.js            # DOM Metadata extractor
│   ├── popup.html            # Extension popup UI
│   ├── popup.js              # Event handlers & storage sync
│   ├── styles.css            # Extension styling
│   └── icons/                # Extension branding icons
│
├── backend/                  # FastAPI Python Backend
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py           # FastAPI entry point & CORS configuration
│   │   ├── config.py         # System settings via Pydantic
│   │   ├── db.py             # Database engine & sessions
│   │   ├── models/           # SQLAlchemy ORM schemas
│   │   ├── schemas/          # Pydantic API schemas
│   │   ├── routes/           # REST endpoints (Activities, Sessions, Insights, Privacy)
│   │   ├── services/         # Business logic services
│   │   ├── ai/               # OCR, Mock & Real AI Providers
│   │   ├── analytics/        # Productivity scoring & anomaly engines
│   │   └── privacy/          # Pre-capture domain exclusion filter
│   └── tests/                # Pytest unit & integration tests
│
└── dashboard/                # Streamlit Analytics Dashboard
    ├── app.py                # Dashboard entry point
    ├── components/           # UI components & sidebar navigation
    ├── charts/               # Plotly interactive graphs
    └── utils/                # API client helper
```

---

## 🚀 Quick Start Guide

### Prerequisites

- Python 3.11 or higher
- Google Chrome browser (v100+)

### 1. Backend Setup

```bash
cd backend
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

# Run FastAPI server:
uvicorn app.main:app --reload --port 8000
```

Backend OpenAPI documentation available at: `http://127.0.0.1:8000/docs`

### 2. Streamlit Dashboard Setup

In a new terminal window:

```bash
cd dashboard
st run app.py
```

Dashboard will open at: `http://localhost:8501`

### 3. Chrome Extension Setup

1. Open Chrome and navigate to `chrome://extensions`
2. Enable **Developer mode** (toggle in top right)
3. Click **Load unpacked**
4. Select the `extension/` directory from this project
5. Click the VisionXtension extension icon in your toolbar
6. Click **[ START MONITORING ]** to begin tracking!

---

## 🔒 Privacy & Safety Guarantee

VisionXtension DOES NOT collect or log:
- Passwords or credentials
- Keystrokes
- Credit card numbers or financial forms
- Personal messages
- Screenshot images to persistent storage (by default)

---

## 📄 Documentation Integrity

This codebase strictly maintains architectural documentation consistency:
- **`Decision.md`**: Documents *WHY* architectural decisions were made.
- **`FLOW.md`**: Documents *HOW* execution travels through files and functions.

---

## 📜 License

MIT License — see [LICENSE](LICENSE) for full details.
