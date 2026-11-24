"""Safe, non-browser redirect resolution for URL analysis."""

import ipaddress
import logging
import os
import socket
from threading import Lock
from time import monotonic
from urllib.parse import urljoin, urlparse, urlunparse

import requests

LOGGER = logging.getLogger(__name__)
MAX_REDIRECTS = 5
CONNECT_TIMEOUT = float(os.getenv("URL_RESOLVER_CONNECT_TIMEOUT", "3"))
READ_TIMEOUT = float(os.getenv("URL_RESOLVER_READ_TIMEOUT", "5"))
MAX_RESPONSE_BYTES = 64 * 1024
CACHE_TTL = 300
SHORTENER_DOMAINS = {
    "bit.ly", "cutt.ly", "tinyurl.com", "t.co", "ow.ly", "is.gd", "buff.ly",
    "rebrand.ly", "shorturl.at", "tiny.cc", "s.id", "soo.gd", "rb.gy",
}
BLOCKED_HOSTNAMES = {
    "localhost", "localhost.localdomain", "metadata.google.internal",
    "metadata.google.com", "instance-data.ec2.internal", "169.254.169.254",
}
_CACHE = {}
_CACHE_LOCK = Lock()


def _safe_url(url):
    if not isinstance(url, str) or not url.strip():
        return None, "invalid URL"
    candidate = url.strip().strip("<>\"'.,!?;:)]}")
    parsed = urlparse(candidate)
    if parsed.scheme.lower() not in {"http", "https"}:
        return None, "only HTTP and HTTPS URLs are allowed"
    if parsed.username is not None or parsed.password is not None:
        return None, "URLs containing credentials are not allowed"
    try:
        port = parsed.port
    except ValueError:
        return None, "unsafe port"
    if port is not None and not 1 <= port <= 65535:
        return None, "unsafe port"
    hostname = (parsed.hostname or "").rstrip(".").lower()
    if not hostname or len(hostname) > 253 or any(ch.isspace() for ch in hostname):
        return None, "invalid hostname"
    if hostname in BLOCKED_HOSTNAMES or hostname.endswith(".localhost"):
        return None, "blocked host"
    try:
        address = ipaddress.ip_address(hostname)
        addresses = [address]
    except ValueError:
        try:
            addresses = [ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(hostname, port or 443, type=socket.SOCK_STREAM)]
        except (socket.gaierror, OSError, ValueError):
            return None, "hostname could not be resolved"
    if not addresses or any(not address.is_global for address in addresses):
        return None, "host resolves to a non-public address"
    netloc = f"[{hostname}]" if ":" in hostname else hostname
    if port is not None:
        netloc = f"{netloc}:{port}"
    return urlunparse((parsed.scheme.lower(), netloc, parsed.path or "/", "", parsed.query, "")), None


def _safe_domain(url):
    return (urlparse(url).hostname or "").lower() or None


def _result(submitted, reason=None, **fields):
    normalized, validation_reason = _safe_url(submitted)
    submitted_url = normalized or submitted
    data = {
        "submitted_url": submitted_url,
        "submitted_domain": _safe_domain(normalized) if normalized else None,
        "is_shortened": bool(normalized and _safe_domain(normalized) in SHORTENER_DOMAINS),
        "redirect_status": "not_needed" if normalized and _safe_domain(normalized) not in SHORTENER_DOMAINS else "failed",
        "redirect_count": 0,
        "redirect_chain": [submitted_url] if submitted_url else [],
        "final_url": normalized if normalized and _safe_domain(normalized) not in SHORTENER_DOMAINS else None,
        "final_domain": _safe_domain(normalized) if normalized and _safe_domain(normalized) not in SHORTENER_DOMAINS else None,
        "final_ip": None,
        "final_destination_verified": bool(normalized and _safe_domain(normalized) not in SHORTENER_DOMAINS),
        "failure_reason": reason or validation_reason,
    }
    data.update(fields)
    return data


def resolve_url(url, session=None):
    """Resolve up to five redirects without rendering or processing response bodies."""
    initial, validation_reason = _safe_url(url)
    if not initial:
        return _result(url, validation_reason)
    with _CACHE_LOCK:
        cached = _CACHE.get(initial)
        if cached and monotonic() - cached[0] < CACHE_TTL:
            return dict(cached[1])
    host = _safe_domain(initial)
    if host not in SHORTENER_DOMAINS:
        try:
            addresses = [ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(host, urlparse(initial).port or 443, type=socket.SOCK_STREAM)]
        except (socket.gaierror, OSError, ValueError):
            return _result(initial, "hostname could not be resolved", redirect_status="failed", final_url=None, final_domain=None, final_destination_verified=False)
        result = _result(initial, redirect_status="not_needed", final_url=initial, final_domain=host, final_ip=str(next((a for a in addresses if a.is_global), addresses[0])), final_destination_verified=True, failure_reason=None)
        with _CACHE_LOCK:
            _CACHE[initial] = (monotonic(), dict(result))
        return result
    current = initial
    chain = [current]
    client = session or requests.Session()
    for count in range(1, MAX_REDIRECTS + 1):
        try:
            response = client.request("GET", current, allow_redirects=False, stream=True, timeout=(CONNECT_TIMEOUT, READ_TIMEOUT), headers={"User-Agent": "ViberGuard URL safety checker"})
            try:
                location = response.headers.get("Location")
                try:
                    if int(response.headers.get("Content-Length", 0) or 0) > MAX_RESPONSE_BYTES:
                        return _result(initial, "response exceeded safety limit", redirect_status="failed", redirect_count=count - 1, redirect_chain=chain)
                except (TypeError, ValueError):
                    pass
                if response.status_code not in {301, 302, 303, 307, 308} or not location:
                    parsed = urlparse(current)
                    try:
                        addresses = [ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)]
                    except (socket.gaierror, OSError, ValueError):
                        return _result(initial, "final hostname could not be resolved", redirect_status="failed", redirect_count=count - 1, redirect_chain=chain)
                    public = next((address for address in addresses if address.is_global), None)
                    if not public:
                        return _result(initial, "final host is not public", redirect_status="failed", redirect_count=count - 1, redirect_chain=chain)
                    result = _result(initial, redirect_status="resolved", redirect_count=count - 1, redirect_chain=chain, final_url=current, final_domain=parsed.hostname, final_ip=str(public), final_destination_verified=True, failure_reason=None)
                    with _CACHE_LOCK:
                        _CACHE[initial] = (monotonic(), dict(result))
                    return result
                if count == MAX_REDIRECTS:
                    return _result(initial, "redirect limit exceeded", redirect_status="failed", redirect_count=count, redirect_chain=chain)
                target, join_reason = _safe_url(urljoin(current, location))
                if not target:
                    return _result(initial, join_reason, redirect_status="failed", redirect_count=count - 1, redirect_chain=chain)
                current = target
                chain.append(current)
            finally:
                response.close()
        except requests.Timeout:
            return _result(initial, "redirect resolution timed out", redirect_status="failed", redirect_count=count - 1, redirect_chain=chain)
        except (requests.RequestException, socket.gaierror, OSError):
            LOGGER.warning("URL resolution failed: host=%s step=%s", _safe_domain(current), count)
            return _result(initial, "redirect resolution failed", redirect_status="failed", redirect_count=count - 1, redirect_chain=chain)
    return _result(initial, "redirect resolution failed", redirect_status="failed", redirect_chain=chain)


def clear_cache():
    with _CACHE_LOCK:
        _CACHE.clear()
