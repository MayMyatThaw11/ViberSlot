import socket
import sys
from pathlib import Path
from unittest.mock import Mock

import requests

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

import url_resolver


def public_dns(*args, **kwargs):
    return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]


def response(status, location=None):
    item = Mock(status_code=status, headers={})
    if location:
        item.headers["Location"] = location
    return item


def setup_function():
    url_resolver.clear_cache()


def test_normal_url_is_verified(monkeypatch):
    monkeypatch.setattr(url_resolver.socket, "getaddrinfo", public_dns)
    result = url_resolver.resolve_url("https://example.com/path")
    assert result["final_destination_verified"] is True
    assert result["final_domain"] == "example.com"


def test_shortener_resolves_cutt_and_bitly(monkeypatch):
    monkeypatch.setattr(url_resolver.socket, "getaddrinfo", public_dns)
    session = Mock()
    for shortener in ("cutt.ly/2tJPabN2", "bit.ly/test"):
        session.request.side_effect = [response(302, "https://example.com/final"), response(200)]
        result = url_resolver.resolve_url("https://" + shortener, session=session)
        assert result["final_destination_verified"] is True
        assert result["final_domain"] == "example.com"
        url_resolver.clear_cache()


def test_redirect_loop_and_limit(monkeypatch):
    monkeypatch.setattr(url_resolver.socket, "getaddrinfo", public_dns)
    session = Mock()
    session.request.side_effect = [response(302, "https://cutt.ly/again")] * 6
    result = url_resolver.resolve_url("https://cutt.ly/start", session=session)
    assert result["final_destination_verified"] is False
    assert "redirect" in result["failure_reason"]


def test_timeout_and_private_targets_are_inconclusive(monkeypatch):
    monkeypatch.setattr(url_resolver.socket, "getaddrinfo", public_dns)
    session = Mock()
    session.request.side_effect = requests.Timeout()
    assert url_resolver.resolve_url("https://bit.ly/test", session=session)["final_destination_verified"] is False
    assert url_resolver.resolve_url("https://127.0.0.1/")["final_destination_verified"] is False
    assert url_resolver.resolve_url("https://169.254.169.254/")["final_destination_verified"] is False
    assert url_resolver.resolve_url("https://[fd00::1]/")["final_destination_verified"] is False
    assert url_resolver.resolve_url("https://[::1]/")["final_destination_verified"] is False
    assert url_resolver.resolve_url("ftp://example.com/")["final_destination_verified"] is False
    assert url_resolver.resolve_url("https://user:pass@example.com/")["final_destination_verified"] is False


def test_public_redirect_to_private_is_blocked(monkeypatch):
    monkeypatch.setattr(url_resolver.socket, "getaddrinfo", public_dns)
    session = Mock()
    session.request.return_value = response(302, "http://10.0.0.1/internal")
    result = url_resolver.resolve_url("https://bit.ly/test", session=session)
    assert result["final_destination_verified"] is False
    assert result["redirect_count"] == 0
