import logging

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path

from prediction import predict_text

from fastapi.middleware.cors import CORSMiddleware
from url_extractor import extract_urls, extract_domain
from services.apivoid_service import check_url_reputation
from ip_intel import get_ip_information
from explanation import generate_explanation
from risk_score import calculate_risk_score, calculate_overall_assessment
from url_resolver import resolve_url
from report_generator import generate_cyber_report, generate_report_pdf
from services.notification_service import (
    deliver_security_alert,
    get_notification_status,
    notification_configuration,
    queue_security_alert,
)


app = FastAPI(
    title="ViberGuard API"
)
LOGGER = logging.getLogger("viberguard")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
class MessageRequest(BaseModel):
    message: str
    notification_preferences: dict = {}


class ReportRequest(BaseModel):
    message: str
    scan_result: dict


class TestNotificationRequest(BaseModel):
    channel: str
    language: str = "en"



@app.get("/")
def home():
    return {
        "message": "ViberGuard API Running"
    }



@app.post("/predict")
def predict(request: MessageRequest, background_tasks: BackgroundTasks):
    message = request.message

    result = predict_text(
        message
    )


    urls = extract_urls(message)
    url_results = []
    for url in urls:
        try:
            resolution = resolve_url(url)
        except Exception:
            LOGGER.warning("URL resolution failed before analysis: submitted_domain=%s", extract_domain(url))
            resolution = {
                "submitted_url": url, "submitted_domain": extract_domain(url), "is_shortened": True,
                "redirect_status": "failed", "redirect_count": 0, "redirect_chain": [url],
                "final_url": None, "final_domain": None, "final_ip": None,
                "final_destination_verified": False, "failure_reason": "redirect resolution failed",
            }
        submitted_reputation = check_url_reputation(resolution["submitted_url"])
        final_reputation = {"status": "inconclusive", "message": "Final destination could not be verified.", "final_risk_level": "Inconclusive"}
        ip_info = {}
        if resolution["final_destination_verified"] and resolution.get("final_url"):
            try:
                final_reputation = check_url_reputation(resolution["final_url"])
                ip_info = get_ip_information(resolution.get("final_ip"))
            except Exception:
                LOGGER.warning("Threat intelligence failed: submitted_domain=%s final_domain=%s", resolution.get("submitted_domain"), resolution.get("final_domain"))
                final_reputation = {"status": "unavailable", "message": "Final destination reputation is unavailable.", "final_risk_level": "Unknown"}
        elif not resolution.get("is_shortened"):
            final_reputation = submitted_reputation
        # Keep legacy aliases, but make the final-destination objects authoritative.
        url_results.append({
            "url": url,
            "domain": resolution.get("submitted_domain") or extract_domain(url),
            "submitted_url": resolution.get("submitted_url"),
            "submitted_domain": resolution.get("submitted_domain"),
            "is_shortened": resolution.get("is_shortened", False),
            "redirect": resolution,
            "apivoid": final_reputation,
            "submitted_apivoid": submitted_reputation,
            "final_apivoid": final_reputation,
            "ipinfo": ip_info,
        })
    url = urls[0] if urls else None
    domain = extract_domain(url)
    threat_info = (url_results[0]["final_apivoid"] if url_results else {"status": "not_called", "message": "No URL detected.", "final_risk_level": "Unknown"})

    explanation = generate_explanation(
        message=message,
        prediction=result["prediction"],
        confidence=result["confidence"],
        url=url,
        threat_intelligence=threat_info,
    )

    risk_assessment = calculate_risk_score(
        confidence=result["confidence"],
        threat_intelligence=threat_info,
        message=message,
        url=url,
    )
    overall_assessment = calculate_overall_assessment(result["prediction"], url_results)
    overall_risk_score = risk_assessment["risk_score"]
    evidence_complete = not url_results or all(
        (item.get("redirect") or {}).get("final_destination_verified") is True
        for item in url_results
    )


    response = {

        "prediction":
        result["prediction"],


        "confidence": result["confidence"],
        "confidence_is_calibrated": False,


        "url": url,
        "urls": url_results,


        "domain":
        domain,


        "threat_intelligence": threat_info,
        "message_assessment": {"prediction": result["prediction"], "confidence": result["confidence"], "confidence_is_calibrated": False},
        "message_model_assessment": {"prediction": result["prediction"], "confidence": result["confidence"], "confidence_is_calibrated": False},
        "url_reputation": url_results[0]["final_apivoid"] if url_results else {"status": "not_submitted", "final_risk_level": "Unknown"},
        "overall_risk_score": overall_risk_score,
        "evidence_completeness": "Complete" if evidence_complete else "Incomplete URL evidence",
        "risk_components": risk_assessment.get("components", {}),


        "explanation":
        explanation,


        "risk_assessment": risk_assessment,
        "overall_assessment": overall_assessment,
        "overall_security_assessment": overall_assessment

    }
    alert_input = dict(response)
    alert_input["message"] = message
    alert_input["notification_preferences"] = request.notification_preferences or {}
    event_id = queue_security_alert(alert_input)
    if event_id:
        response["alert_event_id"] = event_id
        response["alert_status"] = {"status": "queued", "event_id": event_id}
        background_tasks.add_task(deliver_security_alert, alert_input)
    else:
        response["alert_status"] = {"status": "not_triggered"}
    return response


@app.get("/notifications/configuration")
def notification_configuration_status():
    """Expose only whether server-side configuration exists, never its values."""
    return notification_configuration()


@app.get("/notifications/status/{event_id}")
def notification_status(event_id: str):
    status = get_notification_status(event_id)
    if status.get("status") == "not_found":
        raise HTTPException(status_code=404, detail="Notification event not found")
    return status


@app.post("/notifications/test")
def test_notification(request: TestNotificationRequest, background_tasks: BackgroundTasks):
    if request.channel not in {"telegram", "email"}:
        raise HTTPException(status_code=400, detail="channel must be telegram or email")
    result = {
        "message": "Explicit ViberGuard notification test.",
        "prediction": "SCAM",
        "confidence": 0,
        "confidence_is_calibrated": False,
        "urls": [],
        "overall_assessment": {"level": "High Risk"},
        "notification_preferences": {"enable_telegram": request.channel == "telegram", "enable_email": request.channel == "email", "alert_level": "ALL_SCAM_CLASSIFICATIONS", "language": request.language if request.language in {"en", "mm"} else "en"},
    }
    event_id = queue_security_alert(result)
    background_tasks.add_task(deliver_security_alert, result)
    return {"event_id": event_id, "status": "queued"}


@app.post("/generate-report")
def generate_report(data: ReportRequest):
    scan_result = data.scan_result or {}
    report = generate_cyber_report(
        message=data.message,
        prediction=scan_result.get("prediction"),
        confidence=scan_result.get("confidence"),
        url=scan_result.get("url"),
        domain=scan_result.get("domain"),
        threat_intelligence=scan_result.get("threat_intelligence"),
        risk_assessment=scan_result.get("risk_assessment"),
        explanation=scan_result.get("explanation"),
    )

    pdf_path = generate_report_pdf(
        report,
        output_dir=Path(__file__).resolve().parent / "reports",
    )
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=Path(pdf_path).name,
    )
