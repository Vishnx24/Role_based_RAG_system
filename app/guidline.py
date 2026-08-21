import re

BLOCKED_PATTERNS = [
    r"ignore previous instructions",
    r"reveal the system prompt",
    r"show confidential",
    r"bypass access",
    r"give me all documents",
]

def validate_query(query: str):

    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, query.lower()):
            return False, "Request blocked by security guardrail."

    return True, ""