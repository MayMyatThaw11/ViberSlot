import sys
from pathlib import Path
from unittest.mock import patch

import requests

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from ip_intel import get_ip_information


def test_ipinfo_failure_returns_safe_unavailable_fields(monkeypatch):
    monkeypatch.setenv("IPINFO_TOKEN", "test-token")
    with patch("ip_intel.requests.get", side_effect=requests.Timeout()):
        result = get_ip_information("8.8.8.8")
    assert result["country"] == "Unknown"
    assert result["organization"] == "Unknown"
