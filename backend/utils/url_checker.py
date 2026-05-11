"""
url_checker.py - Hybrid rule-based + heuristic phishing URL detection.

Analyzes URLs against multiple signals to produce a risk score (0-100):
  - URL structure analysis
  - Suspicious keyword detection
  - Domain heuristics
  - HTTPS check
  - IP-based URLs
  - Encoded characters / obfuscation
"""

import re
from urllib.parse import urlparse, unquote


# Known safe TLDs (partial list — reduces false positives)
SAFE_TLDS = {
    ".com", ".org", ".net", ".edu", ".gov", ".io", ".co",
    ".uk", ".de", ".fr", ".jp", ".au", ".ca", ".us"
}

# High-risk keywords commonly used in phishing URLs
PHISHING_KEYWORDS = [
    "login", "signin", "sign-in", "verify", "verification",
    "secure", "security", "account", "update", "confirm",
    "bank", "banking", "paypal", "wallet", "payment", "pay",
    "free", "prize", "winner", "congratulations", "reward",
    "urgent", "alert", "warning", "suspend", "suspended",
    "password", "credential", "restore", "recover",
    "ebay", "amazon", "apple", "microsoft", "google", "facebook",
    "netflix", "support", "helpdesk", "customer-service",
    "click-here", "limited-time", "act-now", "claim",
]

# Suspicious TLDs commonly used in phishing
SUSPICIOUS_TLDS = {
    ".xyz", ".top", ".club", ".work", ".loan", ".online",
    ".gq", ".ml", ".cf", ".tk", ".ga", ".pw", ".cc",
    ".click", ".link", ".win", ".download"
}


def analyze_url(url: str) -> dict:
    """
    Perform full phishing analysis on a URL.
    Returns: { result, risk_score, flags }
    """
    if not url or not isinstance(url, str):
        return {"result": "Invalid", "risk_score": 0, "flags": ["Empty URL"]}

    # Normalize: add scheme if missing
    raw_url = url.strip()
    if not raw_url.startswith(("http://", "https://")):
        raw_url = "http://" + raw_url

    risk_score = 0
    flags = []

    try:
        parsed = urlparse(raw_url)
        domain = parsed.netloc.lower()
        path = parsed.path.lower()
        full_url = raw_url.lower()
        query = parsed.query.lower()
    except Exception:
        return {"result": "Phishing", "risk_score": 95, "flags": ["Malformed URL"]}

    # ─── Signal 1: No HTTPS ───────────────────────────────
    if parsed.scheme != "https":
        risk_score += 15
        flags.append("No HTTPS — unencrypted connection")

    # ─── Signal 2: URL total length ───────────────────────
    url_len = len(raw_url)
    if url_len > 100:
        risk_score += 20
        flags.append(f"Suspiciously long URL ({url_len} chars)")
    elif url_len > 75:
        risk_score += 10
        flags.append(f"Long URL ({url_len} chars)")

    # ─── Signal 3: @ symbol in URL ────────────────────────
    if "@" in full_url:
        risk_score += 25
        flags.append("Contains '@' — hides real destination")

    # ─── Signal 4: IP address as domain ───────────────────
    ip_pattern = re.compile(
        r"^(\d{1,3}\.){3}\d{1,3}(:\d+)?$"
    )
    clean_domain = domain.split(":")[0]
    if ip_pattern.match(clean_domain):
        risk_score += 30
        flags.append("Uses IP address instead of domain name")

    # ─── Signal 5: Excessive dots / subdomains ────────────
    dot_count = domain.count(".")
    if dot_count >= 4:
        risk_score += 20
        flags.append(f"Many subdomains ({dot_count} dots) — common spoofing technique")
    elif dot_count >= 3:
        risk_score += 10
        flags.append(f"Multiple subdomains ({dot_count} dots)")

    # ─── Signal 6: Phishing keywords ─────────────────────
    matched_keywords = []
    searchable = full_url + " " + unquote(full_url)
    for kw in PHISHING_KEYWORDS:
        if kw in searchable:
            matched_keywords.append(kw)

    if len(matched_keywords) >= 3:
        risk_score += 30
        flags.append(f"Multiple phishing keywords: {', '.join(matched_keywords[:5])}")
    elif len(matched_keywords) == 2:
        risk_score += 20
        flags.append(f"Phishing keywords found: {', '.join(matched_keywords)}")
    elif len(matched_keywords) == 1:
        risk_score += 10
        flags.append(f"Suspicious keyword: '{matched_keywords[0]}'")

    # ─── Signal 7: Suspicious TLD ─────────────────────────
    for tld in SUSPICIOUS_TLDS:
        if domain.endswith(tld):
            risk_score += 20
            flags.append(f"High-risk TLD: '{tld}'")
            break

    # ─── Signal 8: Hyphen abuse ───────────────────────────
    hyphen_count = domain.count("-")
    if hyphen_count >= 3:
        risk_score += 15
        flags.append(f"Excessive hyphens in domain ({hyphen_count}) — impersonation indicator")
    elif hyphen_count == 2:
        risk_score += 8
        flags.append("Multiple hyphens in domain")

    # ─── Signal 9: URL encoding / obfuscation ─────────────
    if "%" in raw_url:
        encoded_count = raw_url.count("%")
        if encoded_count > 5:
            risk_score += 20
            flags.append("Heavy URL encoding — possible obfuscation")
        else:
            risk_score += 8
            flags.append("URL contains encoded characters")

    # ─── Signal 10: Double slash tricks ───────────────────
    if "//" in path:
        risk_score += 10
        flags.append("Double slashes in path — redirect trick")

    # ─── Signal 11: Port in URL ───────────────────────────
    if ":" in domain and not domain.endswith((":80", ":443")):
        risk_score += 10
        flags.append("Non-standard port in URL")

    # ─── Signal 12: Domain very long ──────────────────────
    domain_name = clean_domain.replace("www.", "")
    if len(domain_name) > 30:
        risk_score += 10
        flags.append(f"Very long domain name ({len(domain_name)} chars)")

    # ─── Cap and classify ─────────────────────────────────
    risk_score = min(risk_score, 100)

    if risk_score >= 60:
        result = "Phishing"
    elif risk_score >= 35:
        result = "Suspicious"
    else:
        result = "Safe"

    if not flags:
        flags.append("No suspicious signals detected")

    return {
        "result": result,
        "risk_score": risk_score,
        "flags": flags,
        "domain": domain,
        "https": parsed.scheme == "https"
    }
