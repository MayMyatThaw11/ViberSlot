"""Server-side Telegram Bot API delivery for ViberGuard security alerts."""

import logging
import os

import requests

LOGGER = logging.getLogger(__name__)


def _result(status, error_category=None):
    return {"status": status, "error_category": error_category}


def send_telegram_alert(alert: dict) -> dict:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return _result("disabled", "not_configured")

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": alert["telegram_text"]},
            timeout=float(os.getenv("ALERT_HTTP_TIMEOUT", "8")),
        )
        if response.status_code == 429:
            return _result("failed", "rate_limited")
        if not 200 <= response.status_code < 300:
            return _result("failed", "telegram_http_error")
        try:
            payload = response.json()
        except ValueError:
            return _result("failed", "malformed_response")
        if not isinstance(payload, dict) or payload.get("ok") is not True:
            return _result("failed", "telegram_rejected")
        return _result("sent")
    except requests.Timeout:
        return _result("failed", "timeout")
    except requests.ConnectionError:
        return _result("failed", "connection_failure")
    except requests.RequestException:
        return _result("failed", "request_failure")
    except (KeyError, TypeError):
        return _result("failed", "malformed_alert")
