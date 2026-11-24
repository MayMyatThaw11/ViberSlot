# ViberGuard

FastAPI backend and React/Vite frontend for Burmese Viber scam message analysis.

ViberGuard — AI-Powered Viber Scam Detection.

## Setup

Create a virtual environment and run `pip install -r requirements.txt`. Copy `.env.example` to `backend/.env` and set `APIVOID_API_KEY` and `IPINFO_TOKEN`. Start the API with `uvicorn main:app --app-dir backend --reload`, then run `npm run dev`.

The TF-IDF/SVM message prediction remains separate from URL reputation. The backend extracts unique HTTP(S) URLs, normalizes bare domains with HTTPS, rejects malformed/local/private addresses, checks each URL with APIVoid, and uses the existing IPinfo service only for a returned public server IP. Results are cached in memory for the process lifetime. Suspicious URLs are never opened.

APIVoid calls consume account credits and submitted URLs are sent to third parties. A missing key, quota/rate limit, timeout, malformed response, or outage is shown as unavailable; no safe result is fabricated. Low risk means “No known threat detected”, not a guarantee of safety.

Run tests with `pytest -q`. Tests mock HTTP calls and never call APIVoid or IPinfo.
