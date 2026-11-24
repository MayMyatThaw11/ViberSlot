import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from services import apivoid_service as service


def response(payload, status=200):
    item = Mock(status_code=status)
    item.json.return_value = payload
    return item


def setup_function():
    service.clear_cache()


def test_normalizes_bare_domain_and_parses_high_risk(monkeypatch):
    monkeypatch.setenv("APIVOID_API_KEY", "test-key")
    payload = {"risk_score": {"result": 85}, "domain_blacklist": {"detections": 2, "engines_count": 80, "detection_rate": "2/80"}, "server_details": {"ip": "8.8.8.8", "country_name": "US", "isp": "Example", "asn": "AS1"}}
    with patch.object(service.requests, "post", return_value=response(payload)) as post:
        result = service.check_url_reputation("example.com")
    assert result["normalized_url"] == "https://example.com/"
    assert result["final_risk_level"] == "High Risk"
    assert result["blacklist_detections"] == 2
    post.assert_called_once()


def test_missing_fields_is_unknown_or_invalid(monkeypatch):
    monkeypatch.setenv("APIVOID_API_KEY", "test-key")
    with patch.object(service.requests, "post", return_value=response({"domain_blacklist": {}})):
        result = service.check_url_reputation("https://example.com")
    assert result["status"] == "invalid_response"


def test_errors_and_validation(monkeypatch):
    monkeypatch.delenv("APIVOID_API_KEY", raising=False)
    assert service.check_url_reputation("http://127.0.0.1") ["status"] == "invalid_url"
    assert service.check_url_reputation("https://example.com")["status"] == "missing_api_key"
    monkeypatch.setenv("APIVOID_API_KEY", "test-key")
    with patch.object(service.requests, "post", side_effect=service.requests.Timeout()):
        assert service.check_url_reputation("https://example.com")["status"] == "timeout"
    with patch.object(service.requests, "post", return_value=response({}, 429)):
        assert service.check_url_reputation("https://rate.example")["status"] == "http_429"
