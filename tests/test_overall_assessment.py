import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from risk_score import calculate_overall_assessment


def item(level, score=None, detections=0):
    return {"apivoid": {"final_risk_level": level, "risk_score": score, "blacklist_detections": detections}}


def test_scam_is_not_overridden_by_low_risk_url():
    assert calculate_overall_assessment("SCAM", [item("Low Risk", 10)]) ["level"] == "High Caution"


def test_conflicting_scam_and_high_risk_url_is_high_risk():
    assert calculate_overall_assessment("SCAM", [item("High Risk", 90)]) ["level"] == "High Risk"
    assert calculate_overall_assessment("NORMAL", [item("High Risk", 90)]) ["level"] == "Suspicious/High Risk"


def test_submitted_url_is_not_clickable():
    source = (Path(__file__).parents[1] / "frontend/src/components/ExtractedUrlCard.jsx").read_text()
    assert '<code>{url}</code>' in source
    assert 'href={url}' not in source
