from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


def _value(data, key, default="Unknown"):
    return data.get(key, default) if isinstance(data, dict) else default


def generate_cyber_report(
    message,
    prediction,
    confidence,
    url,
    domain,
    threat_intelligence,
    risk_assessment,
    explanation,
):
    """Build a structured, user-independent cybersecurity report."""
    threat_intelligence = threat_intelligence or {}
    risk_assessment = risk_assessment or {}
    explanation = explanation or {}
    english_explanation = explanation.get("english", {})

    prediction = prediction or "UNKNOWN"
    confidence = confidence if confidence is not None else 0
    risk_level = _value(risk_assessment, "risk_level", "UNKNOWN")
    risk_score = _value(risk_assessment, "risk_score", 0)
    threat_category = _value(threat_intelligence, "threat_category", "Unknown")
    malicious_count = _value(threat_intelligence, "malicious_count", 0)
    total_scans = _value(threat_intelligence, "total_scans", 0)
    has_url = bool(url)

    if prediction == "SCAM":
        summary = (
            f"The analyzed Viber message was classified as SCAM with {confidence}% confidence. "
            "Review the detected indicators before taking action."
        )
    else:
        summary = (
            f"The analyzed Viber message was classified as {prediction} with {confidence}% confidence. "
            "Continue to verify unexpected requests."
        )

    if has_url:
        summary += " A URL was extracted for threat intelligence review."
    if malicious_count > 0:
        summary += " VirusTotal reported malicious detections for the URL."

    recommendations = list(english_explanation.get("recommendations", []))
    if "phishing" in str(threat_category).lower():
        recommendations.append("Block the suspicious URL and avoid entering credentials.")
    if malicious_count > 0:
        recommendations.append("Report the sender and remove the message.")
    if not recommendations:
        recommendations.append("Verify unexpected requests through an official contact channel.")

    deduplicated_recommendations = list(dict.fromkeys(recommendations))
    reasons = list(english_explanation.get("reasons", []))
    if has_url and not any("URL" in reason or "url" in reason for reason in reasons):
        reasons.append("An embedded URL was extracted from the message.")

    severity_explanation = {
        "HIGH": "High severity: multiple indicators suggest the message may cause account, financial, or information loss.",
        "MEDIUM": "Medium severity: some indicators require verification before the recipient takes action.",
        "LOW": "Low severity: no strong risk signal was identified by the current analysis.",
    }.get(risk_level, "Severity could not be determined from the available scan data.")

    return {
        "report_id": str(uuid4()),
        "generated_time": datetime.now(timezone.utc).isoformat(),
        "executive_summary": {
            "detection_result": prediction,
            "threat_severity": risk_level,
            "summary": summary,
        },
        "message_analysis": {
            "original_message": message,
            "message_length": len(message or ""),
            "detected_urls": [url] if url else [],
            "scam_indicators": reasons,
        },
        "detection_result": {
            "prediction": prediction,
            "confidence": confidence,
            "model": "TF-IDF + SVM",
        },
        "threat_intelligence": {
            "url_reputation": _value(threat_intelligence, "reputation"),
            "threat_category": threat_category,
            "malicious_count": malicious_count,
            "total_scans": total_scans,
        },
        "ioc_information": {
            "url": url or "Unknown",
            "domain": domain or "Unknown",
            "ip_address": _value(threat_intelligence, "ip_address"),
            "country": _value(threat_intelligence, "country"),
            "asn": _value(threat_intelligence, "asn"),
            "hosting_provider": _value(threat_intelligence, "hosting_provider"),
        },
        "risk_assessment": {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "severity_explanation": severity_explanation,
        },
        "security_recommendations": deduplicated_recommendations,
    }


def generate_report_pdf(report, output_dir="reports"):
    """Write a report PDF and return its path. Requires the reportlab package."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    pdf_path = output_path / f"Viber_Scam_Report_{timestamp}.pdf"
    styles = getSampleStyleSheet()
    story = [Paragraph("ViberGuard Cybersecurity Report", styles["Title"]), Spacer(1, 0.2 * inch)]

    sections = [
        ("Report ID", report["report_id"]),
        ("Generated", report["generated_time"]),
        ("Executive Summary", report["executive_summary"]["summary"]),
        ("Detection", str(report["detection_result"])),
        ("Threat Intelligence", str(report["threat_intelligence"])),
        ("IOC Information", str(report["ioc_information"])),
        ("Risk Assessment", str(report["risk_assessment"])),
        ("Recommendations", "<br/>".join(f"• {item}" for item in report["security_recommendations"])),
    ]
    for heading, content in sections:
        story.extend([Paragraph(f"<b>{heading}</b>", styles["Heading2"]), Paragraph(str(content), styles["BodyText"]), Spacer(1, 0.12 * inch)])

    SimpleDocTemplate(str(pdf_path), pagesize=letter).build(story)
    return str(pdf_path)
