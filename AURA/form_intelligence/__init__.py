"""
Form Intelligence Module

Progressive, profile-based form filling with safety-first design.
"""

from .profile_store import ProfileStore
from .browser_form_detection import detect_browser_form_fields
from .field_resolution import resolve_and_fill_field
from .desktop_form_detection import detect_desktop_form_fields
from .ocr_fallback import ocr_form_fallback
from .form_intelligence import fill_form_intelligently

__all__ = [
    "ProfileStore",
    "detect_browser_form_fields",
    "resolve_and_fill_field",
    "detect_desktop_form_fields",
    "ocr_form_fallback",
    "fill_form_intelligently",
]

