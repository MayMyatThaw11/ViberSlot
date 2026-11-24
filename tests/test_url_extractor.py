import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))

from url_extractor import extract_urls


def test_extracts_unique_urls_with_and_without_scheme():
    assert extract_urls("See https://Example.com/a and example.com/a and http://other.example") == ["https://example.com/a", "http://other.example/"]
