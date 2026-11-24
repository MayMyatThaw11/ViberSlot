import re
from services.apivoid_service import normalize_url


URL_PATTERN = re.compile(r"(?:https?://|www\.)[^\s<>\"']+|(?<![@\w.-])(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}(?:/[^\s<>\"']*)?", re.I)


def extract_urls(text):
    """Return unique normalized URLs from a message, preserving message order."""
    found = []
    seen = set()
    for match in URL_PATTERN.findall(text or ""):
        normalized = normalize_url(match)
        if normalized and normalized not in seen:
            seen.add(normalized)
            found.append(normalized)
    return found


def extract_url(text):
    """Backward-compatible first normalized URL helper."""
    urls = extract_urls(text)
    return urls[0] if urls else None


def extract_domain(url):
    """Return the hostname from a URL, or None if the URL is invalid/missing."""
    if not url:
        return None

    normalized = normalize_url(url)
    if not normalized:
        return None
    from urllib.parse import urlparse
    return urlparse(normalized).hostname
