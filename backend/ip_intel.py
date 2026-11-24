import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parent / ".env")
load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def _default_response():
    return {
        "country": "Unknown",
        "asn": "Unknown",
        "organization": "Unknown",
        "hosting_provider": "Unknown",
    }


def get_ip_information(ip_address):
    """Return country and organization details for an IP address."""
    if not ip_address or ip_address == "Unknown":
        return _default_response()

    token = os.getenv("IPINFO_TOKEN")
    if not token:
        return _default_response()

    try:
        response = requests.get(
            f"https://ipinfo.io/{ip_address}",
            params={"token": token},
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        organization = data.get("org", "Unknown")
        asn_match = re.match(r"^(AS\d+)\s*(.*)$", organization)
        asn = asn_match.group(1) if asn_match else data.get("asn", "Unknown")
        organization_name = asn_match.group(2).strip() if asn_match and asn_match.group(2).strip() else organization

        return {
            "country": data.get("country", "Unknown"),
            "asn": asn,
            "organization": organization_name,
            "hosting_provider": organization_name,
        }
    except (requests.RequestException, ValueError, TypeError):
        return _default_response()
