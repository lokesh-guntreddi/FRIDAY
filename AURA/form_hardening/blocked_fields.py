import logging

BLOCKED_KEYS = {
    "password",
    "otp",
    "pin",
    "cvv",
    "cvc",
    "ccnumber",
    "cardnumber",
    "ccexp",
    "ssn",
    "aadhaar",
    "pan",
    "passport",
}


def is_blocked_field(semantic_key: str) -> bool:
    if not semantic_key:
        return False
    blocked = semantic_key.lower() in BLOCKED_KEYS
    if blocked:
        logging.info(f"[FORM HARDENING] BLOCKED_SENSITIVE: {semantic_key}")
    return blocked

