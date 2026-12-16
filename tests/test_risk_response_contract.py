import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from fastapi import BackgroundTasks
import main


def test_predict_response_contains_separate_overall_risk_fields():
    with patch.object(main, "predict_text", return_value={"prediction": "SCAM", "confidence": 94}), \
         patch.object(main, "extract_urls", return_value=[]), \
         patch.object(main, "queue_security_alert", return_value=None):
        result = main.predict(main.MessageRequest(message="urgent payment"), BackgroundTasks())
    assert result["overall_risk_score"] == result["risk_assessment"]["risk_score"]
    assert result["message_assessment"]["prediction"] == "SCAM"
    assert "url_reputation" in result
    assert "overall_assessment" in result
    assert "evidence_completeness" in result
    assert "risk_components" in result


def test_risk_card_uses_backend_score_and_does_not_hardcode_94():
    source = (
    Path(__file__).parents[1]
    / "frontend/src/components/RiskCard.jsx"
).read_text(encoding="utf-8")
    assert "overall_risk_score" in source
    assert "${displayScore} / 100" in source
    assert "94 / 100" not in source
    assert "URL Reputation" in source
