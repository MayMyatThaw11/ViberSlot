"""Server-side SMTP delivery for ViberGuard security alerts."""

import logging
import os
import smtplib
from email.message import EmailMessage

LOGGER = logging.getLogger(__name__)


def _result(status, error_category=None):
    return {"status": status, "error_category": error_category}


def send_email_alert(alert: dict) -> dict:
    host = os.getenv("SMTP_HOST", "").strip()
    username = os.getenv("SMTP_USERNAME", "").strip()
    password = os.getenv("SMTP_APP_PASSWORD", "").strip()
    sender = os.getenv("ALERT_FROM_EMAIL", "").strip()
    recipient = os.getenv("ALERT_TO_EMAIL", "").strip()
    if not all((host, username, password, sender, recipient)):
        return _result("disabled", "not_configured")

    message = EmailMessage()
    message["Subject"] = alert["email_subject"]
    message["From"] = sender
    message["To"] = recipient
    message.set_content(alert["email_text"], charset="utf-8")
    try:
        port = int(os.getenv("SMTP_PORT", "587"))
        use_tls = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
        with smtplib.SMTP(host, port, timeout=float(os.getenv("ALERT_HTTP_TIMEOUT", "8"))) as smtp:
            if use_tls:
                smtp.starttls()
            smtp.login(username, password)
            smtp.send_message(message)
        return _result("sent")
    except smtplib.SMTPAuthenticationError:
        return _result("failed", "smtp_authentication")
    except smtplib.SMTPRecipientsRefused:
        return _result("failed", "invalid_recipient")
    except smtplib.SMTPException:
        return _result("failed", "smtp_error")
    except (TimeoutError, OSError, ValueError):
        return _result("failed", "connection_failure")

