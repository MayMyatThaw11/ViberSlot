# ViberGuard technical and user guide

Updated 25 November 2026

ViberGuard is a local web application for reviewing suspected scam messages, with a focus on Burmese Viber messages. Users paste message text into a browser, run analysis, review the message classification and URL findings, and optionally download a PDF report. This guide explains how to operate the application and maintain its current implementation.

ViberGuard does not connect directly to a Viber account, read conversations automatically, or block senders. Analysis begins when a user submits text.

## Contents

1. Features and user workflow
2. Installation and startup
3. Configuration
4. Architecture and project structure
5. Classification and risk interpretation
6. API reference
7. Training and development
8. Data handling and operational limits
9. Troubleshooting

## Features and user workflow

The interface provides English and Myanmar language options, light and dark themes, a technical results view, and a simplified view for users who prefer less technical detail. It displays message classification, model confidence, extracted URLs, available threat intelligence, risk information, and explanations.

To analyze a message:

1. Open http://127.0.0.1:5173 while both servers are running.
2. Paste the message into the input area. Submit the complete message for context.
3. Select the analysis button and wait for the results. URL checks can take longer than text classification.
4. Review the message classification and each URL result separately. A normal-looking message can contain a dangerous link, and a low-risk URL result does not override a scam text classification.
5. Switch to the simplified view if needed. Use the language and theme controls to adjust the interface.
6. Use the report button to download the current result as a PDF. If you edit the message after a scan, analyze it again before downloading a report so the text and results match.

The URL card supports copying a URL without opening it. Unavailable reputation data or an unverified destination means that evidence is incomplete; it is not a safe verdict.

Theme, display mode, and language preferences persist in browser local storage. The current message and scan result are held in React state; the current interface has no persistent scan-history feature.

## Installation and startup

### Requirements

- Windows PowerShell for the commands below.
- Python with pip. Python 3.13 is installed on the current development machine and successfully imported the backend during startup verification.
- Node.js and npm. The installed Vite package declares Node.js `^20.19.0 || >=22.12.0`; the current machine uses Node.js 24.13.1.
- Internet access for dependency installation, URL checks, IP lookups, and configured notifications.

Text classification uses local model files. Those files are already present in `backend/model`.

### Install dependencies

Run these commands from PowerShell:

```powershell
cd D:\ViberSLotScam
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd install
npm.cmd --prefix frontend install
```

Using the virtual environment Python directly avoids needing to activate a PowerShell script. On subsequent launches, reuse the environment and installed dependencies.

### Configure the backend

The current project already has `backend/.env`. Edit it locally without sharing its secret values. For a fresh checkout, create it only if it does not exist:

```powershell
if (-not (Test-Path backend/.env)) {
    Copy-Item .env.example backend/.env
}
```

Set the external service credentials described below. Restart the backend after configuration changes.

### Start the backend

In the first terminal:

```powershell
cd D:\ViberSLotScam
.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

The API runs at http://127.0.0.1:8000. Interactive API documentation is available at http://127.0.0.1:8000/docs. A request to `/` returns a message saying that the ViberGuard API is running.

### Start the frontend

In a second terminal:

```powershell
cd D:\ViberSLotScam
npm.cmd --prefix frontend run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open http://127.0.0.1:5173. Keep both terminals open. Press Ctrl+C in each terminal to stop these foreground servers. If a server is already running in the background, reuse it rather than launching another copy on the same port.

The frontend API address is set in `frontend/src/services/api.js` to `http://127.0.0.1:8000`. Changing the backend port requires updating that address.

## Configuration

The backend loads `backend/.env` and also supports a root `.env` fallback. Keep credentials on the backend; do not add them to frontend source files.

| Variable | Purpose | Example or default |
| --- | --- | --- |
| `APIVOID_API_KEY` | URL reputation service credential | Your own API key |
| `IPINFO_TOKEN` | IP country and organization lookup credential | Your own token |
| `APIVOID_TIMEOUT` | APIVoid request timeout in seconds | `15` |
| `TELEGRAM_BOT_TOKEN` | Telegram bot credential | Empty until configured |
| `TELEGRAM_CHAT_ID` | Telegram alert destination | Empty until configured |
| `SMTP_HOST` | Email server | `smtp.gmail.com` in example file |
| `SMTP_PORT` | Email server port | `587` |
| `SMTP_USERNAME` | Email authentication username | Your account |
| `SMTP_APP_PASSWORD` | Email authentication secret | Your app password |
| `SMTP_USE_TLS` | Email TLS setting | `true` |
| `ALERT_FROM_EMAIL` | Alert sender address | Your configured sender |
| `ALERT_TO_EMAIL` | Alert recipient address | Your chosen recipient |
| `ALERT_COOLDOWN_SECONDS` | Duplicate alert suppression interval | `300` |
| `ALERT_MAX_PER_HOUR` | Process-local alert limit | `10` |
| `ALERT_HTTP_TIMEOUT` | Alert HTTP timeout | `8` |

Without APIVoid credentials, URL reputation is unavailable. Without an IPinfo token, IP details return unknown values. Local text classification remains a separate function.

Telegram is an automatic server-side channel for qualifying results when configured. Email requires the relevant notification preference in the API request as well as SMTP configuration. The current browser scan helper sends only the message, so it does not enable email through the normal UI. Notification status and configuration are exposed through API endpoints; there is no current notification settings panel in the main interface.

## Architecture and project structure

The browser sends JSON to FastAPI. FastAPI runs the local text model, extracts URLs, checks destinations and reputation, calculates risk information, and returns a structured response. Qualifying alerts are delivered through background tasks. PDF generation is a separate request.

```text
Browser interface using React and Vite
                  |
                  | POST /predict
                  v
             FastAPI backend
                  |
      +-----------+--------------------+
      |                                |
TF-IDF and SVM                 URL extraction and resolution
local message model                    |
                               APIVoid and IPinfo
      |                                |
      +-----------+--------------------+
                  |
       Risk assessment and explanations
                  |
         JSON results to the browser

Optional branches: Telegram or email alerts; PDF report generation
```

| Location | Responsibility |
| --- | --- |
| `backend/main.py` | FastAPI routes and analysis orchestration |
| `backend/prediction.py` | Loads the vectorizer and SVM and classifies text |
| `backend/model/` | Serialized model and vectorizer |
| `backend/url_extractor.py` | URL extraction and normalization |
| `backend/url_resolver.py` | Destination validation and supported short-link resolution |
| `backend/services/apivoid_service.py` | URL reputation requests and process-local cache |
| `backend/ip_intel.py` | IPinfo lookups |
| `backend/risk_score.py` | Numeric scoring and categorical assessment |
| `backend/explanation.py` | Explanation generation |
| `backend/services/notification_service.py` | Alert policy, suppression, and delivery status |
| `backend/report_generator.py` | Report content and PDF generation |
| `backend/reports/` | Generated PDF files |
| `frontend/src/App.jsx` | Main scan and report workflow |
| `frontend/src/components/` | Interface controls and result cards |
| `frontend/src/locales/` | English and Myanmar translations |
| `frontend/src/services/api.js` | Backend HTTP client |
| `training/train_model.py` | Model training and evaluation script |
| `dataset/` | Training CSV files |
| `tests/` | Backend automated tests |

## Classification and risk interpretation

### Message model

The model transforms text with TF-IDF and predicts with a linear support vector classifier. Label `1` maps to `SCAM`; other predicted labels map to `NORMAL`.

The training script uses word unigrams and bigrams, at most 5,000 TF-IDF features, sublinear term frequency, and `SVC(kernel="linear", probability=True)`. It splits the configured CSV into 80 percent training data and 20 percent test data, with stratification and split random state 42.

The displayed confidence is the largest predicted class probability multiplied by 100 and rounded to two decimals. The API explicitly marks it `confidence_is_calibrated: false`. It should not be described as a validated probability that a message is fraudulent or as model accuracy.

### URL processing

The backend extracts unique URLs, normalizes supported bare domains, and rejects malformed or non-public destinations. Known shortening services are resolved using bounded server-side HTTP requests, with destination checks on redirect targets. The resolver uses a five-step request-loop limit, request timeouts, and a five-minute cache.

Ordinary domains are validated and DNS-resolved without the same shortener-following process. The `final_destination_verified` field describes the resolver's checks; it does not establish that a site is trustworthy.

APIVoid checks submitted and, when verified, final destination URLs. IPinfo adds information about the resolved public IP. APIVoid results are cached in memory for the running process. API failures, exhausted credits, or missing credentials remain unavailable or inconclusive results.

### Categorical assessment

The categorical assessment combines text and URL evidence while keeping their results separate:

| Message result | URL evidence | Overall assessment |
| --- | --- | --- |
| SCAM | At least one verified high-risk URL | High Risk |
| SCAM | URLs exist but no verified high-risk URL | High Caution |
| NORMAL | At least one verified high-risk URL | Suspicious/High Risk |
| NORMAL | All URLs verified and classified low risk | Low Known Risk |
| Otherwise | Includes messages with no URL | Unknown |

A text-only message can therefore show SCAM while the combined assessment is Unknown. Always read the message result alongside the combined label.

### Numeric risk score

The current numeric formula is:

```text
risk = 0.50 × model confidence
     + 0.30 × URL signal
     + 0.20 × scam-language indicator score
```

Scores up to 30 are LOW, scores above 30 through 70 are MEDIUM, and higher scores are HIGH. Language indicators include reward, urgency, action, investment or gambling terms, and money patterns.

This is a heuristic score, not a calibrated fraud probability. The implementation uses confidence in the winning class, including NORMAL, and the first URL for the numeric URL component. Consequently, a confident NORMAL result can still increase the numeric score, and multi-URL categorical evidence can differ from the numeric summary. Use the separate message and per-URL findings to interpret the result.

The response's `evidence_completeness` concerns destination verification; it does not guarantee that APIVoid or IPinfo returned complete intelligence.

## API reference

The default API base URL is `http://127.0.0.1:8000`.

| Method | Route | Behavior |
| --- | --- | --- |
| GET | `/` | Basic API status message |
| POST | `/predict` | Analyze message text and URLs |
| POST | `/generate-report` | Generate and return a PDF from supplied message and scan result |
| GET | `/notifications/configuration` | Report whether server-side channel configuration exists |
| GET | `/notifications/status/{event_id}` | Return an alert event status; unknown events return 404 |
| POST | `/notifications/test` | Queue a notification test; can send real configured notifications |
| GET | `/docs` | Interactive API documentation |

### Prediction request

```json
{
  "message": "Message text to analyze",
  "notification_preferences": {
    "enable_email": false,
    "language": "en"
  }
}
```

`message` is required. Notification preferences are optional. Email policy values include `HIGH_RISK_ONLY`, `ALL_SCAM_CLASSIFICATIONS`, and the default `SUSPICIOUS_AND_HIGH_RISK`. Telegram follows the server-side alert policy independently of a frontend enable switch.

Important response fields include `prediction`, `confidence`, `confidence_is_calibrated`, `message_assessment`, `urls`, `url_reputation`, `risk_assessment`, `risk_components`, `overall_assessment`, `evidence_completeness`, `explanation`, and `alert_status`. A qualifying response may also contain `alert_event_id`.

Each URL result contains submitted URL information, redirect findings, submitted reputation, final reputation, and IP details. Legacy top-level `url`, `domain`, and `threat_intelligence` fields summarize the first URL.

A PowerShell request can be made as follows. A qualifying result may trigger configured Telegram alerts:

```powershell
$payload = @{ message = 'Hello, see you tomorrow.' } | ConvertTo-Json
$result = Invoke-RestMethod -Uri http://127.0.0.1:8000/predict `
    -Method Post -ContentType 'application/json' -Body $payload
$result | ConvertTo-Json -Depth 12
```

### PDF request

Send a JSON object containing `message` and `scan_result` to `/generate-report`. The response is `application/pdf`. The route writes a PDF into `backend/reports` before returning it.

The endpoint uses the supplied scan result rather than recomputing it. Reports are summaries of submitted findings, not tamper-proof evidence. The current generator uses legacy first-URL fields and English explanation content; it is not a complete export of every per-URL result.

### Notification status

Delivery statuses include queued, delivering, complete, suppressed, disabled, and failed at the event or channel level. A complete event does not necessarily mean every channel delivered successfully; inspect each channel outcome. Status and duplicate suppression state are in memory and reset when the backend restarts.

The notification test route accepts `channel` equal to `telegram` or `email`, and optional `language` equal to `en` or `mm`. Because Telegram is automatic for qualifying results, an email test can also activate the configured Telegram channel.

## Training and development

### Retraining

Training is optional because serialized model files already exist. The script imports pandas, which is not listed in the current `requirements.txt`, so install it before retraining:

```powershell
cd D:\ViberSLotScam
.\.venv\Scripts\python.exe -m pip install pandas
Set-Location training
..\.venv\Scripts\python.exe train_model.py
Set-Location ..
```

Run the script from `training` because it uses relative paths. It currently reads `dataset/Viber_Scam_Dataset_Final_300_Ready_for_ML.csv`. The separate 600-record-named CSV is present but is not selected by the script.

Training overwrites `backend/model/svm_model.pkl` and `backend/model/tfidf_vectorizer.pkl`. Preserve copies first if you need the previous model. Restart the backend after retraining. The script prints accuracy, precision, recall, F1, and a classification report. These values should be recorded from an actual evaluation run; no accuracy claim is implied by the UI confidence value.

### Development checks

From the project root:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd run lint
npm.cmd run build
```

Tests cover URL extraction and resolution, APIVoid, IP intelligence, notifications, categorical assessment, and risk response contracts. External calls are mocked in the relevant test suites. The frontend build outputs to `frontend/dist`. Building the frontend does not start or deploy the backend.

## Data handling and operational limits

Message text is submitted to the local backend for classification. URLs are sent to APIVoid, public IP addresses are sent to IPinfo, and supported short links can cause server-side requests to external destinations. The application does not open those links in the user's browser during analysis. The older README statement that suspicious URLs are never opened should be understood in light of this server-side resolution behavior.

Configured alerts send classification and domain-related summaries through Telegram or email. Generated PDFs include message and analysis content and remain in `backend/reports`; the current implementation does not provide an automatic report-retention cleanup policy.

There is no database-backed scan history or user-account system in the reviewed workflow. The API permits all CORS origins and does not implement route authentication. The local setup binds servers to loopback. A public deployment needs a separate review of authentication, access controls, TLS, request limits, outbound URL handling, and retention before exposure.

Current implementation limitations include:

- Model quality depends on the training data and evaluation; unfamiliar wording and language variation can produce false positives or false negatives.
- URL intelligence depends on external services and available credits. Low known risk is not proof of safety.
- Numeric risk and categorical assessment use different logic and can disagree.
- Model files are loaded at backend startup. Missing or incompatible files prevent startup.
- PDF generation retains legacy fields and some VirusTotal wording even though the active prediction path uses APIVoid. Review report output before treating its provider labels as authoritative.
- UI labels such as an online engine indicator are presentation elements, not independent health monitoring.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `python`, `py`, or `npm` is not found | Check runtime installation and PATH, then reopen the terminal |
| PowerShell blocks `npm.ps1` | Use `npm.cmd` as shown above |
| Missing Python module | Install requirements using the same Python executable used to launch Uvicorn |
| Missing pandas during training | Install pandas into that environment |
| Model file not found | Confirm both `.pkl` files exist in `backend/model`; restore or retrain them |
| Model version compatibility error | Use compatible scikit-learn dependencies or retrain in the intended environment |
| Address already in use | Reuse the existing server or identify and stop the process occupying the port |
| Frontend cannot analyze | Open `/docs`, check backend logs, and verify the API address in `api.js` |
| URL reputation unavailable | Check APIVoid credentials, connectivity, quota, and returned status |
| IP details unknown | Check IPinfo credentials and whether a public IP was resolved |
| Short-link result inconclusive | Inspect the redirect failure reason; DNS, timeout, destination validation, or redirect limits may apply |
| Alerts do not arrive | Check channel configuration and per-channel status; inspect suppression and email preferences |
| PDF generation fails | Check backend logs and write access to `backend/reports` |

For the background servers started during the local setup session, diagnostic output is under `.run-logs`. Foreground launches display logs directly in their terminals.

## Implementation references

This guide describes the implementation in `backend/main.py`, `backend/prediction.py`, `backend/risk_score.py`, `backend/url_resolver.py`, `backend/services/apivoid_service.py`, `backend/services/notification_service.py`, `backend/report_generator.py`, `frontend/src/App.jsx`, `frontend/src/services/api.js`, and `training/train_model.py`. Configuration examples come from `.env.example`; dependency declarations are in `requirements.txt` and the root and frontend `package.json` files.

