"""Alert policy, privacy-safe payloads, deduplication, and delivery status."""

import hashlib
import html
import logging
import os
import re
import time
import uuid
from datetime import datetime, timezone
from threading import Lock

from .email_alert_service import send_email_alert
from .telegram_alert_service import send_telegram_alert

LOGGER = logging.getLogger(__name__)
SUSPICIOUS_RISK_SCORE = 40
_STATUS = {}
_FINGERPRINTS = {}
_DELIVERY_TIMES = []
_LOCK = Lock()


def shouldSendSecurityAlert(analysisResult: dict) -> bool:
    """Return whether an analysis meets the existing verified-risk policy."""
    if not analysisResult or not str(analysisResult.get("message", "")).strip():
        return False
    if analysisResult.get("validation_error"):
        return False
    classification = str(analysisResult.get("prediction") or analysisResult.get("classification") or "").upper()
    overall = str((analysisResult.get("overall_assessment") or {}).get("level") or analysisResult.get("overallRisk") or "").upper()
    if classification == "SCAM" or overall in {"HIGH RISK", "SUSPICIOUS", "SUSPICIOUS/HIGH RISK", "HIGH CAUTION"}:
        return True
    for item in analysisResult.get("urls") or []:
        intel = item.get("apivoid") or {}
        try:
            score = float(intel.get("risk_score"))
        except (TypeError, ValueError):
            score = 0
        try:
            detections = int(intel.get("blacklist_detections") or 0)
        except (TypeError, ValueError):
            detections = 0
        if score >= SUSPICIOUS_RISK_SCORE or detections > 0 or intel.get("is_phishing_heuristic") is True or intel.get("is_suspicious_domain") is True:
            return True
    return False


def _redact(text: str) -> str:
    text = re.sub(r"https?://[^\s]+|www\.[^\s]+", "[link redacted]", text or "")
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email redacted]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)", "[phone redacted]", text)
    text = re.sub(r"\b(?:otp|pin|password|passcode)\s*[:=-]?\s*\S+", "[credential redacted]", text, flags=re.I)
    return text[:160]


def _first_url(result):
    urls = result.get("urls") or []
    return urls[0] if urls else {}


def build_security_alert(result: dict, language="en") -> dict:
    url = _first_url(result)
    intel = url.get("apivoid") or {}
    classification = str(result.get("prediction") or "UNKNOWN").upper()
    overall = (result.get("overall_assessment") or {}).get("level") or "Unknown"
    score = intel.get("risk_score")
    detections = intel.get("blacklist_detections")
    timestamp = datetime.now(timezone.utc).isoformat()
    fingerprint_source = "|".join((_redact(result.get("message", "")), "|".join(x.get("domain", "") for x in result.get("urls") or []), classification, overall))
    event_id = hashlib.sha256(fingerprint_source.encode("utf-8")).hexdigest()[:24]
    domain = url.get("domain") or "Not available"
    url_risk = str(score) if score is not None else "Not available"
    action = "Do not open unfamiliar links or share passwords, OTP codes, personal details, or payment information."
    low_url_note = "The message text was classified as a scam. A low URL reputation score does not override the message classification." if classification == "SCAM" and score is not None and score < SUSPICIOUS_RISK_SCORE else ""
    if language == "mm":
        title = "ViberGuard လုံခြုံရေးသတိပေးချက်"
        body = ("ViberGuard မှ စစ်ဆေးထားသောစာတွင် လိမ်လည်မှု သို့မဟုတ် အန္တရာယ်ရှိသော Link ညွှန်ပြချက်များကို တွေ့ရှိထားပါသည်။\n\n"
                f"စာအမျိုးအစား: {classification}\nအန္တရာယ်အဆင့်: {overall}\nURL ပါဝင်မှု: {'ရှိသည်' if url else 'မရှိပါ'}\nDomain: {domain}\nURL အန္တရာယ်: {url_risk}\nအချိန်: {timestamp}\n\n"
                f"အကြံပြုချက်:\n{action}\n{low_url_note}")
        subject = "[ViberGuard] ဖြစ်နိုင်သော လိမ်လည်စာ သတိပေးချက်"
    else:
        title = "ViberGuard Security Alert"
        body = ("ViberGuard detected possible scam or malicious-link indicators in a message submitted for analysis.\n\n"
                f"Message classification: {classification}\nOverall risk: {overall}\nURL detected: {'Yes' if url else 'No'}\nDomain: {domain}\nURL risk: {url_risk}\nTime: {timestamp}\n\n"
                f"Recommended action:\n{action}\n{low_url_note}")
        subject = "[ViberGuard] Potential Scam Message Detected"
    return {"event_id": event_id, "timestamp": timestamp, "classification": classification, "score": result.get("confidence"), "score_calibrated": bool(result.get("confidence_is_calibrated")), "overall_risk": overall, "url_present": bool(url), "normalized_domain": domain, "url_risk_score": score, "blacklist_detection_count": detections, "phishing_indicator": intel.get("is_phishing_heuristic"), "suspicious_domain_indicator": intel.get("is_suspicious_domain"), "recommended_action": action, "selected_language": language, "telegram_text": f"{title}\n\n{body}", "email_subject": subject, "email_text": f"{title}\n\n{body}", "email_html": f"<h2>{html.escape(title)}</h2><p>{html.escape(body).replace(chr(10), '<br>')}</p>"}


def _preference_enabled(result, channel):
    preferences = result.get("notification_preferences") or {}
    if channel == "telegram":
        # Telegram is an automatic server-side channel; the UI never controls
        # or reports its delivery state.
        return shouldSendSecurityAlert(result)
    if not preferences.get(f"enable_{channel}", False):
        return False
    level = preferences.get("alert_level", "SUSPICIOUS_AND_HIGH_RISK")
    classification = str(result.get("prediction") or "").upper()
    overall = str((result.get("overall_assessment") or {}).get("level") or "").upper()
    if level == "HIGH_RISK_ONLY":
        return overall in {"HIGH RISK", "SUSPICIOUS/HIGH RISK"}
    if level == "ALL_SCAM_CLASSIFICATIONS":
        return classification == "SCAM" or shouldSendSecurityAlert(result)
    return shouldSendSecurityAlert(result)


def _status(event_id):
    return _STATUS.get(event_id, {"event_id": event_id, "status": "not_found"})


def deliver_security_alert(result: dict):
    alert = build_security_alert(result, (result.get("notification_preferences") or {}).get("language", "en"))
    event_id = alert["event_id"]
    now = time.time()
    cooldown = int(os.getenv("ALERT_COOLDOWN_SECONDS", "300"))
    max_per_hour = int(os.getenv("ALERT_MAX_PER_HOUR", "10"))
    with _LOCK:
        _DELIVERY_TIMES[:] = [stamp for stamp in _DELIVERY_TIMES if now - stamp < 3600]
        previous = _FINGERPRINTS.get(event_id)
        if previous and now - previous < cooldown:
            _STATUS[event_id] = {"event_id": event_id, "status": "suppressed", "telegram": {"status": "suppressed"}, "email": {"status": "suppressed"}, "timestamp": alert["timestamp"]}
            return
        if len(_DELIVERY_TIMES) >= max_per_hour:
            _STATUS[event_id] = {"event_id": event_id, "status": "suppressed", "telegram": {"status": "suppressed", "error_category": "hourly_limit"}, "email": {"status": "suppressed", "error_category": "hourly_limit"}, "timestamp": alert["timestamp"]}
            return
        _FINGERPRINTS[event_id] = now
        _DELIVERY_TIMES.append(now)
        _STATUS[event_id] = {"event_id": event_id, "status": "delivering", "telegram": {"status": "queued"}, "email": {"status": "queued"}, "timestamp": alert["timestamp"]}
    for channel, sender in (("telegram", send_telegram_alert), ("email", send_email_alert)):
        if not _preference_enabled(result, channel):
            outcome = {"status": "disabled"}
        else:
            outcome = sender(alert)
        with _LOCK:
            _STATUS[event_id][channel] = {"status": outcome.get("status", "failed")}
            if outcome.get("error_category"):
                _STATUS[event_id][channel]["error_category"] = outcome["error_category"]
            _STATUS[event_id]["status"] = "complete"
        LOGGER.info("notification channel=%s event_id=%s status=%s timestamp=%s", channel, event_id, outcome.get("status"), alert["timestamp"])


def queue_security_alert(result):
    if not shouldSendSecurityAlert(result):
        return None
    return build_security_alert(result, (result.get("notification_preferences") or {}).get("language", "en"))["event_id"]


def get_notification_status(event_id):
    with _LOCK:
        return dict(_status(event_id))


def notification_configuration():
    return {"telegram_configured": bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID")), "email_configured": bool(all(os.getenv(key) for key in ("SMTP_HOST", "SMTP_USERNAME", "SMTP_APP_PASSWORD", "ALERT_FROM_EMAIL", "ALERT_TO_EMAIL")))}
