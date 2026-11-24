"""APIVoid URL reputation integration with safe validation and session cache."""

import ipaddress
import logging
import os
from pathlib import Path
from threading import Lock
from urllib.parse import urlparse, urlunparse

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

LOGGER = logging.getLogger(__name__)
APIVOID_ENDPOINT = "https://api.apivoid.com/v2/url-reputation"
DEFAULT_TIMEOUT = float(os.getenv("APIVOID_TIMEOUT", "15"))
HIGH_RISK_SCORE = 70
SUSPICIOUS_RISK_SCORE = 40
SHORTENING_SERVICES = {"bit.ly": "bit.ly", "cutt.ly": "cutt.ly", "tinyurl.com": "TinyURL"}
_CACHE = {}
_CACHE_LOCK = Lock()


def normalize_url(url: str) -> str | None:
    """Normalize an HTTP(S) URL without resolving or opening it."""
    if not isinstance(url, str):
        return None
    candidate = url.strip().strip("<>\"'.,!?;:)]}")
    if not candidate or "\\" in candidate or any(ch.isspace() for ch in candidate):
        return None
    if "://" not in candidate:
        candidate = f"https://{candidate}"
    parsed = urlparse(candidate)
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        return None
    try:
        port = parsed.port
    except ValueError:
        return None
    if port is not None and not 1 <= port <= 65535:
        return None
    hostname = parsed.hostname.rstrip(".").lower()
    if hostname in {"localhost", "localhost.localdomain"} or hostname.endswith(".localhost"):
        return None
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        address = None
    if address is not None and (address.is_private or address.is_loopback or address.is_link_local or address.is_reserved or address.is_unspecified or address.is_multicast):
        return None
    netloc = hostname
    if parsed.username is not None or parsed.password is not None:
        return None
    if ":" in hostname:
        netloc = f"[{hostname}]"
    if port is not None:
        netloc = f"{netloc}:{port}"
    return urlunparse((parsed.scheme.lower(), netloc, parsed.path or "/", "", parsed.query, ""))


def _result(status, message, url=None, technical_error=None, **fields):
    # Technical details are accepted for internal logging compatibility but are
    # deliberately never returned to the browser.
    result = {"status": status, "message": message, "normalized_url": url}
    result.update({
        "risk_score": None, "blacklist_detections": None, "blacklist_engines_count": None,
        "blacklist_detection_rate": None, "is_phishing_heuristic": None,
        "is_suspicious_domain": None, "is_domain_recent": None, "domain_age_in_days": None,
        "redirect_found": None, "redirect_external": None, "redirect_url": None,
        "server_details": {"ip": None, "country_name": None, "isp": None, "asn": None},
        "final_risk_level": "Unknown",
        "is_shortened_url": False, "shortening_service": None,
    })
    result.update(fields)
    if url:
        host = (urlparse(url).hostname or "").lower()
        result["shortening_service"] = SHORTENING_SERVICES.get(host)
        result["is_shortened_url"] = bool(result["shortening_service"])
    return result


def _value(data, *path):
    for key in path:
        if not isinstance(data, dict):
            return None
        data = data.get(key)
    return data


def _parse(payload, url):
    data = payload.get("data", payload) if isinstance(payload, dict) else {}
    if not isinstance(data, dict):
        raise ValueError("APIVoid response data is not an object")
    score = _value(data, "risk_score", "result")
    if score is None:
        score = _value(data, "risk_score")
    blacklist = data.get("domain_blacklist") or {}
    checks = data.get("security_checks") or {}
    redirect = data.get("redirection") or {}
    server = data.get("server_details") or {}
    try:
        score = float(score) if score is not None else None
    except (TypeError, ValueError):
        score = None
    try:
        detections = int(blacklist.get("detections")) if blacklist.get("detections") is not None else None
    except (TypeError, ValueError):
        detections = None
    if score is None and detections is None:
        raise ValueError("APIVoid response did not contain reputation fields")
    if score is not None and score >= HIGH_RISK_SCORE or (detections or 0) > 0:
        level = "High Risk"
    elif score is not None and score >= SUSPICIOUS_RISK_SCORE:
        level = "Suspicious"
    elif score is not None and score < SUSPICIOUS_RISK_SCORE and (detections or 0) == 0:
        level = "Low Risk"
    else:
        level = "Unknown"
    host = (urlparse(url).hostname or "").lower()
    shortening_service = SHORTENING_SERVICES.get(host)
    return _result("ok", "APIVoid reputation retrieved.", url, risk_score=score,
        blacklist_detections=detections, blacklist_engines_count=blacklist.get("engines_count"),
        blacklist_detection_rate=blacklist.get("detection_rate"),
        is_phishing_heuristic=checks.get("is_phishing_heuristic"),
        is_suspicious_domain=checks.get("is_suspicious_domain"), is_domain_recent=checks.get("is_domain_recent"),
        domain_age_in_days=checks.get("domain_age_in_days"), redirect_found=redirect.get("found"),
        redirect_external=redirect.get("external"), redirect_url=redirect.get("url"),
        server_details={"ip": server.get("ip"), "country_name": server.get("country_name"),
                        "isp": server.get("isp"), "asn": server.get("asn")}, final_risk_level=level,
        is_shortened_url=bool(shortening_service), shortening_service=shortening_service)


def check_url_reputation(url: str, timeout: float = DEFAULT_TIMEOUT) -> dict:
    normalized = normalize_url(url)
    if not normalized:
        return _result("invalid_url", "The URL is invalid or points to a local/private address.")
    with _CACHE_LOCK:
        if normalized in _CACHE:
            cached = dict(_CACHE[normalized])
            cached["status"] = "cached"
            cached["message"] = "Using the cached APIVoid result for this URL."
            return cached
    api_key = os.getenv("APIVOID_API_KEY")
    if not api_key:
        return _result("missing_api_key", "APIVoid is unavailable because APIVOID_API_KEY is not configured.", normalized)
    try:
        response = requests.post(APIVOID_ENDPOINT, headers={"Content-Type": "application/json", "X-API-Key": api_key}, json={"url": normalized}, timeout=timeout)
    except requests.Timeout as exc:
        LOGGER.warning("APIVoid timeout for %s: %s", normalized, exc)
        return _result("timeout", "APIVoid did not respond before the timeout.", normalized, repr(exc))
    except requests.ConnectionError as exc:
        LOGGER.warning("APIVoid connection error: %s", exc)
        return _result("connection_error", "APIVoid could not be reached.", normalized, repr(exc))
    except requests.RequestException as exc:
        LOGGER.warning("APIVoid request error: %s", exc)
        return _result("request_error", "APIVoid request failed.", normalized, repr(exc))
    if response.status_code in {400, 401, 403, 404, 429, 500}:
        messages = {400: "APIVoid rejected the URL.", 401: "APIVoid API key is invalid.", 403: "APIVoid access was forbidden.", 404: "APIVoid endpoint was not found.", 429: "APIVoid rate limit or credits were exhausted.", 500: "APIVoid is temporarily unavailable."}
        return _result(f"http_{response.status_code}", messages[response.status_code], normalized, f"HTTP {response.status_code}")
    if not 200 <= response.status_code < 300:
        return _result("http_error", "APIVoid returned an unexpected HTTP error.", normalized, f"HTTP {response.status_code}")
    try:
        result = _parse(response.json(), normalized)
    except (ValueError, TypeError) as exc:
        LOGGER.warning("Invalid APIVoid response: %s", exc)
        return _result("invalid_response", "APIVoid returned incomplete or invalid JSON.", normalized, repr(exc))
    with _CACHE_LOCK:
        _CACHE[normalized] = dict(result)
    return result


def clear_cache():
    with _CACHE_LOCK:
        _CACHE.clear()
