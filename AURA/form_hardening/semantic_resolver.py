import re
import logging

# Basic mapping of semantic hints to normalized keys
SEMANTIC_MAP = {
    "first": "firstname",
    "firstname": "firstname",
    "first name": "firstname",
    "middle": "middlename",
    "middlename": "middlename",
    "middle name": "middlename",
    "last": "lastname",
    "lastname": "lastname",
    "last name": "lastname",
    "surname": "lastname",
    "family": "lastname",
    "email": "email",
    "mail": "email",
    "phone": "phone",
    "mobile": "phone",
    "cell": "phone",
    "contact": "phone",
    "homephone": "phone",
    "workphone": "phone",
    "address": "address",
    "street": "address",
    "city": "city",
    "state": "state",
    "province": "state",
    "country": "country",
    "zip": "zip",
    "postal": "zip",
    "pincode": "zip",
    "company": "company",
    "employer": "company",
    "job": "job_title",
    "position": "job_title",
    "title": "job_title",
    "website": "website",
    "url": "website",
    "linkedin": "linkedin_url",
    "github": "github_url",
    "dob": "dob",
    "birth": "dob",
    "age": "age",
}


def _normalize(raw: str) -> str:
    """Lowercase, remove numbers/underscores, trim."""
    if not raw:
        return ""
    cleaned = re.sub(r"[_\-]+", " ", raw)
    cleaned = re.sub(r"\d+", "", cleaned)
    cleaned = cleaned.strip().lower()
    return cleaned


def resolve_semantic_field(raw_field: str):
    """
    Map a raw DOM field name/label to a semantic key.
    Returns None if meaning is unclear.
    """
    try:
        cleaned = _normalize(raw_field)
        if not cleaned:
            return None

        # Exact map lookup
        if cleaned in SEMANTIC_MAP:
            return SEMANTIC_MAP[cleaned]

        # Fuzzy contains check
        for hint, target in SEMANTIC_MAP.items():
            if hint in cleaned:
                return target

        return None
    except Exception as e:
        logging.debug(f"[FORM HARDENING] Semantic resolve error for '{raw_field}': {e}")
        return None

