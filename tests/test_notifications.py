import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from services.notification_service import build_security_alert, shouldSendSecurityAlert
from services import notification_service
from services.email_alert_service import send_email_alert
from services.telegram_alert_service import send_telegram_alert


def result(prediction="NORMAL", overall="Unknown", score=None, detections=0, message="hello"):
    return {"message": message, "prediction": prediction, "confidence": 91, "confidence_is_calibrated": False,
            "overall_assessment": {"level": overall}, "urls": ([{"domain": "example.com", "apivoid": {"risk_score": score, "blacklist_detections": detections}}] if score is not None or detections else [])}


def test_trigger_policy():
    assert shouldSendSecurityAlert(result("SCAM"))
    assert shouldSendSecurityAlert(result(overall="Suspicious/High Risk"))
    assert shouldSendSecurityAlert(result(score=40))
    assert shouldSendSecurityAlert(result(detections=1))
    assert not shouldSendSecurityAlert(result())
    assert not shouldSendSecurityAlert(result(score=10))


def test_alert_is_privacy_safe_and_bilingual():
    alert = build_security_alert(result("SCAM", message="Call +1 555 123 4567, OTP 123456 https://example.com/a?token=secret"), "mm")
    assert "+1 555" not in alert["email_text"]
    assert "https://example.com" not in alert["email_text"]
    assert "လုံခြုံရေး" in alert["email_text"]
    assert "secret" not in alert["email_text"]


def test_channels_are_independent_and_deduplicated(monkeypatch):
    notification_service._STATUS.clear(); notification_service._FINGERPRINTS.clear()
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "chat")
    item = result("SCAM"); item["notification_preferences"] = {"enable_telegram": True, "enable_email": True}
    with patch.object(notification_service, "send_telegram_alert", return_value={"status": "failed", "error_category": "timeout"}), patch.object(notification_service, "send_email_alert", return_value={"status": "sent"}):
        notification_service.deliver_security_alert(item)
        first = notification_service.get_notification_status(notification_service.build_security_alert(item)["event_id"])
        notification_service.deliver_security_alert(item)
    assert first["telegram"]["status"] == "failed"
    assert first["email"]["status"] == "sent"
    assert notification_service.get_notification_status(first["event_id"])["status"] == "suppressed"


def test_missing_credentials_are_safe(monkeypatch):
    for key in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "SMTP_HOST", "SMTP_USERNAME", "SMTP_APP_PASSWORD", "ALERT_FROM_EMAIL", "ALERT_TO_EMAIL"):
        monkeypatch.delenv(key, raising=False)
    alert = build_security_alert(result("SCAM"))
    assert send_telegram_alert(alert)["status"] == "disabled"
    assert send_email_alert(alert)["status"] == "disabled"


def test_telegram_is_automatic_without_frontend_preferences(monkeypatch):
    notification_service._STATUS.clear(); notification_service._FINGERPRINTS.clear(); notification_service._DELIVERY_TIMES.clear()
    with patch.object(notification_service, "send_telegram_alert", return_value={"status": "sent"}) as sender:
        notification_service.deliver_security_alert(result("SCAM"))
    sender.assert_called_once()
