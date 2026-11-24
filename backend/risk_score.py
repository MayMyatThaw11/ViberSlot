import re


SHORTENED_DOMAINS = ("bit.ly", "cutt.ly", "tinyurl.com")


def calculate_overall_assessment(prediction, url_results):
    """Deterministic formula: message SCAM + verified high URL => High Risk;
    message SCAM + any URL otherwise => High Caution; NORMAL + verified high URL
    => Suspicious/High Risk; NORMAL + verified low URLs => Low Known Risk;
    every unverified/unknown URL => Unknown. URL reputation never replaces ML.
    """
    is_scam = str(prediction or "").upper() == "SCAM"
    results = url_results or []
    def is_high(item):
        data = item.get("final_apivoid") or item.get("apivoid") or {}
        redirect = item.get("redirect") or {}
        if item.get("final_destination_verified") is False or redirect.get("final_destination_verified") is False:
            return False
        try:
            score = float(data.get("risk_score") or 0)
        except (TypeError, ValueError):
            score = 0
        try:
            detections = int(data.get("blacklist_detections") or 0)
        except (TypeError, ValueError):
            detections = 0
        return data.get("final_risk_level") == "High Risk" or score >= 70 or detections > 0

    high_url = any(is_high(item) for item in results)
    low_url = bool(results) and all(
        (item.get("redirect") or {}).get("final_destination_verified", True)
        and (item.get("final_apivoid") or item.get("apivoid") or {}).get("final_risk_level") == "Low Risk"
        for item in results
    )
    if is_scam and high_url:
        level = "High Risk"
    elif is_scam and results:
        level = "High Caution"
    elif not is_scam and high_url:
        level = "Suspicious/High Risk"
    elif not is_scam and low_url:
        level = "Low Known Risk"
    else:
        level = "Unknown"
    return {"level": level, "reason": "Message classification and URL reputation are assessed separately."}


def _url_risk_score(url, threat_intelligence):
    if not url:
        return 0.0

    threat_intelligence = threat_intelligence or {}
    reputation = str(threat_intelligence.get("reputation") or "Unknown").lower()
    reputation_score = {
        "malicious": 100.0,
        "suspicious": 70.0,
        "clean": 0.0,
        "unknown": 30.0,
    }.get(reputation, 30.0)

    lowered_url = url.lower()
    shortened_score = 80.0 if any(domain in lowered_url for domain in SHORTENED_DOMAINS) else 0.0
    return max(reputation_score, shortened_score)


def _scam_indicator_score(message):
    text = (message or "").lower()
    indicator_groups = [
        (("bonus", "ဘောနပ်စ်"), 18),
        (("reward", "ဆု"), 18),
        (("free", "အခမဲ့"), 14),
        (("urgent", "immediately", "now", "အရေးပေါ်", "ချက်ချင်း"), 16),
        (("click", "open", "tap", "နှိပ်", "ဖွင့်"), 14),
        (("investment", "invest", "gambling", "casino", "bet", "လောင်းကစား", "ရင်းနှီးမြှုပ်နှံ"), 18),
    ]

    score = 0
    for keywords, points in indicator_groups:
        if any(
            re.search(rf"\b{re.escape(keyword)}\b", text) if keyword.isascii() else keyword in text
            for keyword in keywords
        ):
            score += points

    money_pattern = r"(?:[$€£]\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:usd|mmk|kyat|dollars?|ကျပ်))"
    if re.search(money_pattern, text):
        score += 20

    return min(100.0, float(score))


def calculate_risk_score(confidence, threat_intelligence, message="", url=""):
    """Existing deterministic overall formula.

    Overall Risk = (0.50 * ML confidence) + (0.30 * URL signal) +
    (0.20 * scam-language indicators). Thresholds remain LOW <= 30,
    MEDIUM <= 70, otherwise HIGH. Components stay separate for inspection.
    """
    ml_confidence = max(0.0, min(100.0, float(confidence or 0)))
    url_risk = _url_risk_score(url, threat_intelligence)
    indicator_score = _scam_indicator_score(message)

    components = {
        "ml_confidence": round(ml_confidence, 2),
        "url_signal": round(url_risk, 2),
        "scam_language_indicators": round(indicator_score, 2),
        "weights": {"ml_confidence": 0.5, "url_signal": 0.3, "scam_language_indicators": 0.2},
        "thresholds": {"low_max": 30, "medium_max": 70},
    }
    score = (0.5 * ml_confidence) + (0.3 * url_risk) + (0.2 * indicator_score)
    score = round(max(0.0, min(100.0, score)), 2)

    if score <= 30:
        risk_level = "LOW"
    elif score <= 70:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "components": components,
    }
