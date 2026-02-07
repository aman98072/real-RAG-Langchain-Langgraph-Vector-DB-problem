import re   # Regular Expressions module
def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

def detect_issue(text: str) -> str:
    t = text.lower()
    if "payment" in t:
        return "payment issue"
    if "kyc" in t:
        return "kyc issue"
    if "emi" in t:
        return "emi auto-debit issue"
    if "duplicate" in t:
        return "duplicate application"
    return "general tech support issue"


def detect_severity(text: str) -> str:
    t = text.lower()
    if "outage" in t or "system down" in t:
        return "P0"
    if "payment" in t or "financial" in t:
        return "P1"
    if "duplicate" in t or "delay" in t:
        return "P2"
    return "P3"
