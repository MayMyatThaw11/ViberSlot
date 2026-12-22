# Thati (သတိ) — AI-Powered Viber Scam Detection

**Thati (သတိ)** is a bilingual (English & Myanmar) cybersecurity web application for analyzing suspicious Viber messages, checking embedded URLs, and educating users on online scams. It combines a **FastAPI** machine-learning and threat-intelligence backend with a **React + Vite** frontend.

---

## Key Features

- **Scam Message Classification (TF-IDF + SVM)**: Classifies pasted Viber messages as `SCAM` or `NORMAL` with confidence scores (`backend/prediction.py`), kept independent from external URL reputation checks.
- **Safe URL Extraction & Redirect Resolution**: Extracts HTTP(S) URLs, normalizes bare domains, rejects malformed, local, or private IP addresses, and safely resolves shortened links without opening them in a browser (`backend/url_extractor.py`, `backend/url_resolver.py`).
- **Threat Intelligence**: Checks URL reputation via **APIVoid** (`backend/services/apivoid_service.py`) and enriches verified public destination IPs via **IPinfo** (`backend/ip_intel.py`), with in-memory caching for the process lifetime.
- **Risk Scoring & Explanations**: Combines model signals and URL evidence into an overall risk assessment (`backend/risk_score.py`) and clear user-facing explanations (`backend/explanation.py`).
- **Downloadable PDF Reports**: Generates structured cybersecurity assessment PDFs using ReportLab (`POST /generate-report`).
- **Bilingual & Accessible Frontend**:
  - **English & Myanmar (`EN` / `MM`)** localization (`Inter` and `Noto Sans Myanmar` fonts), switching brand name between **Thati** and **သတိ**.
  - **Technical Mode & Elderly Mode**: Tailored views for technical details vs. simplified guidance.
  - **Light & Dark Mode**: Theme-aware UI with transparent light/dark **Thati** logos.
- **Cybersecurity Awareness & Quiz**: Searchable knowledge base, Safety Checklist, downloadable awareness guide PDF, and an interactive **12-question bilingual Cybersecurity Awareness Quiz** with explanations and answer review.
- **Optional Alert Notifications**: Background Telegram and SMTP email alerts for high-risk detections with cooldown and hourly rate limits (`backend/services/notification_service.py`).

---

## Project Structure

```text
├── backend/
│   ├── main.py                  # FastAPI app & API routes
│   ├── prediction.py            # TF-IDF + SVM inference
│   ├── url_extractor.py         # URL parsing & domain extraction
│   ├── url_resolver.py          # Safe redirect resolution
│   ├── threat_intel.py          # Threat intelligence orchestration
│   ├── ip_intel.py              # IPinfo lookup
│   ├── risk_score.py            # Risk & overall assessment calculation
│   ├── explanation.py           # Human-readable scan explanations
│   ├── report_generator.py      # PDF report generation (ReportLab)
│   ├── requirements.txt         # Pinned backend dependencies for deployment
│   ├── model/                   # Saved SVM & TF-IDF .pkl artifacts
│   └── services/                # APIVoid, Telegram, Email, Notification services
├── frontend/
│   ├── index.html               # App entry & metadata
│   ├── package.json             # React 19, Vite, Tailwind CSS, i18next, Axios
│   ├── public/                  # Logos, fonts, awareness-guide.pdf
│   └── src/
│       ├── App.jsx / App.css    # Main shell, navbar, scanner, theme styles
│       ├── components/          # Scanner, ThreatResult, Awareness, Quiz, etc.
│       ├── locales/             # EN/MM translations & quiz/awareness JSON data
│       └── services/api.js      # Axios client (VITE_API_URL / Railway / localhost)
├── dataset/                     # Training/evaluation CSV datasets
├── training/                    # Dataset prep & model training scripts
├── tests/                       # Pytest suite (mocked external HTTP calls)
├── docs/                        # Project documentation
├── .env.example                 # Example backend environment variables
└── requirements.txt             # Root Python dependencies (includes pytest)
```

---

## Tech Stack

- **Backend**: Python, FastAPI, Uvicorn, Pydantic, scikit-learn, NumPy, SciPy, joblib, Requests, python-dotenv, ReportLab
- **Frontend**: React 19, Vite, Tailwind CSS v4, i18next / react-i18next, Axios, oxlint

---

## Local Development Setup

### 1. Backend (FastAPI)

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Copy `.env.example` to `backend/.env` and configure your keys:

```bash
cp .env.example backend/.env
```

Start the API server:

```bash
uvicorn main:app --app-dir backend --reload
```

The backend runs by default at `http://127.0.0.1:8000`.

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

In development (`import.meta.env.DEV`), `frontend/src/services/api.js` automatically targets `http://127.0.0.1:8000` unless `VITE_API_URL` is set.

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Description |
| :--- | :--- |
| `APIVOID_API_KEY` | APIVoid key for URL reputation lookups |
| `IPINFO_TOKEN` | IPinfo token for public IP geolocation/ASN lookup |
| `APIVOID_TIMEOUT` | Request timeout in seconds (default `15`) |
| `TELEGRAM_BOT_TOKEN` | Optional Telegram bot token for security alerts |
| `TELEGRAM_CHAT_ID` | Optional Telegram chat ID for alerts |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_APP_PASSWORD`, `SMTP_USE_TLS` | Optional SMTP settings for email alerts |
| `ALERT_FROM_EMAIL`, `ALERT_TO_EMAIL` | Optional sender and recipient email addresses |
| `ALERT_COOLDOWN_SECONDS`, `ALERT_MAX_PER_HOUR`, `ALERT_HTTP_TIMEOUT` | Alert throttling and timeout settings |

### Frontend

| Variable | Description |
| :--- | :--- |
| `VITE_API_URL` | Overrides the backend API base URL (falls back to `http://127.0.0.1:8000` in dev and `https://viberslot-production.up.railway.app` in production builds) |

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Health check (`{"message": "ViberGuard API Running"}`) |
| `POST` | `/predict` | Analyzes `{"message": "...", "notification_preferences": {...}}` and returns ML prediction, URL/IP threat intelligence, risk score, and explanation |
| `POST` | `/generate-report` | Generates and returns a downloadable PDF report from `{"message": "...", "scan_result": {...}}` |
| `GET` | `/notifications/configuration` | Returns whether server-side Telegram/Email alert configuration is present (never exposes secret values) |
| `GET` | `/notifications/status/{event_id}` | Checks delivery status of a queued alert event |
| `POST` | `/notifications/test` | Queues a test alert (`channel`: `"telegram"` or `"email"`, `language`: `"en"` or `"mm"`) |

---

## Deployment

- **Backend (Railway / Render)**:
  - Install dependencies from `backend/requirements.txt` (pinned to match the trained `.pkl` model environment).
  - Start command: `uvicorn main:app --app-dir backend --host 0.0.0.0 --port $PORT` (or `uvicorn main:app --host 0.0.0.0 --port $PORT` if root directory is `backend/`).
  - Set `APIVOID_API_KEY` and `IPINFO_TOKEN` (plus optional alert variables) in your hosting dashboard.
- **Frontend (Vercel)**:
  - Root directory: `frontend`
  - Build command: `npm run build`
  - Output directory: `dist`
  - Optional env var: `VITE_API_URL=https://viberslot-production.up.railway.app`

---

## Testing & Linting

```bash
# Backend unit & contract tests (mocked HTTP calls; never calls live APIVoid/IPinfo)
pytest -q

# Frontend lint & production build
cd frontend
npm run lint
npm run build
```

---

## Security & Threat Intelligence Notes

- **External API Calls**: APIVoid requests consume account credits and send extracted URLs to third-party threat-intelligence services.
- **No Fabricated Results**: A missing API key, quota/rate limit, timeout, malformed response, or service outage is reported as `unavailable`—no safe result is ever fabricated.
- **Safety Disclaimer**: A "Low risk" result means *"No known threat detected"*, not a guarantee of safety. Always verify unexpected requests independently.
