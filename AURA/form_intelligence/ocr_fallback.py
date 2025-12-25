"""
OCR Fallback - Strict, Last Resort Form Detection

OCR may be used ONLY when:
- No DOM
- No UIA
- Static, non-sensitive form

Rules:
- OCR only suggests fields
- ALWAYS show preview
- NEVER auto-store OCR-derived data
- NEVER auto-submit
"""

import logging
from typing import List, Dict, Optional, Any, Callable

try:
    from vision import analyze_screen, get_all_text_elements
    VISION_AVAILABLE = True
except (ImportError, AttributeError):
    VISION_AVAILABLE = False
    logging.warning("[FORM DETECTION] Vision module not available, OCR fallback disabled")


def ocr_form_fallback(
    confirm_callback: Optional[Callable[[List[Dict[str, Any]]], bool]] = None
) -> List[Dict[str, Any]]:
    """
    Use OCR as last resort to detect form fields.
    
    ENFORCES: Short timeout (≤5s), graceful failure, never blocks execution.
    
    Args:
        confirm_callback: Function to show preview and get confirmation (fields) -> bool
    
    Returns:
        List of suggested field dictionaries (requires confirmation)
        OR dict with status if timeout/error: {"status": "vision_timeout" | "vision_unavailable"}
    """
    fields = []
    
    if not VISION_AVAILABLE:
        logging.warning("[FORM DETECTION] Vision not available, OCR fallback disabled")
        return {"status": "vision_unavailable"}
    
    try:
        # Get all text elements from screen (with SHORT timeout - 5 seconds max)
        try:
            # Note: get_all_text_elements() should have timeout=5, but we'll wrap it here too
            import signal
            import threading
            
            text_elements = None
            ocr_error_occurred = [False]
            ocr_error_msg = [None]
            
            def call_vision():
                try:
                    nonlocal text_elements
                    text_elements = get_all_text_elements()
                except Exception as e:
                    ocr_error_occurred[0] = True
                    ocr_error_msg[0] = str(e)
            
            # Run OCR in a thread with timeout
            ocr_thread = threading.Thread(target=call_vision, daemon=True)
            ocr_thread.start()
            ocr_thread.join(timeout=5.0)  # 5 second timeout
            
            if ocr_thread.is_alive():
                # Thread still running - timeout occurred
                logging.warning("[FORM DETECTION] OCR timeout (5s) - vision API took too long, skipping gracefully")
                return {"status": "vision_timeout"}
            
            if ocr_error_occurred[0]:
                error_str = ocr_error_msg[0].lower()
                if "timeout" in error_str or "read timeout" in error_str:
                    logging.warning("[FORM DETECTION] OCR timeout - vision API unavailable, skipping gracefully")
                    return {"status": "vision_timeout"}
                else:
                    logging.warning(f"[FORM DETECTION] OCR error: {ocr_error_msg[0]}")
                    return {"status": "vision_unavailable"}
            
            if text_elements is None:
                logging.warning("[FORM DETECTION] OCR returned no elements")
                return {"status": "vision_unavailable"}
                
        except Exception as ocr_error:
            # Handle timeout or other OCR errors gracefully
            error_str = str(ocr_error).lower()
            if "timeout" in error_str or "read timeout" in error_str:
                logging.warning("[FORM DETECTION] OCR timeout - vision API took too long, skipping gracefully")
                return {"status": "vision_timeout"}
            else:
                logging.warning(f"[FORM DETECTION] OCR error: {ocr_error}")
                return {"status": "vision_unavailable"}
        
        # Filter for potential form fields (labels, placeholders)
        potential_fields = _identify_form_fields_from_ocr(text_elements)
        
        if not potential_fields:
            logging.info("[FORM DETECTION] No form fields detected via OCR")
            return []  # Return empty list, not error dict
        
        # ALWAYS show preview and get confirmation
        if confirm_callback:
            confirmed = confirm_callback(potential_fields)
            if not confirmed:
                logging.info("[FORM DETECTION] User rejected OCR suggestions")
                return []  # Return empty list
        else:
            # No confirmation callback, log warning and skip
            logging.warning("[FORM DETECTION] OCR detected fields but no confirmation available - skipping")
            return []  # Return empty list
        
        logging.info(f"[FORM DETECTION] OCR detected {len(potential_fields)} form fields (confirmed)")
        return potential_fields
        
    except Exception as e:
        # OCR failure must NOT abort execution
        error_str = str(e).lower()
        if "timeout" in error_str or "read timeout" in error_str:
            logging.warning("[FORM DETECTION] OCR timeout - skipping gracefully")
            return {"status": "vision_timeout"}
        else:
            logging.error(f"[FORM DETECTION ERROR] OCR fallback failed: {e}")
            return {"status": "vision_unavailable"}


def _identify_form_fields_from_ocr(text_elements: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Identify potential form fields from OCR text elements.
    
    Looks for patterns like:
    - Labels followed by input areas
    - Placeholder text
    - Common form field keywords
    """
    fields = []
    
    # Keywords that suggest form fields
    form_keywords = [
        "email", "name", "phone", "address", "city", "state", "zip",
        "country", "company", "college", "linkedin", "github"
    ]
    
    for element in text_elements:
        text = element.get("text", "").lower()
        
        # Check if text contains form keywords
        for keyword in form_keywords:
            if keyword in text:
                # Create a suggested field
                field_key = keyword
                if "email" in text:
                    field_key = "email"
                elif "name" in text:
                    field_key = "name"
                elif "phone" in text or "mobile" in text:
                    field_key = "phone"
                elif "address" in text:
                    field_key = "address"
                elif "company" in text:
                    field_key = "company"
                elif "college" in text or "university" in text:
                    field_key = "college"
                elif "linkedin" in text:
                    field_key = "linkedin_url"
                elif "github" in text:
                    field_key = "github_url"
                
                fields.append({
                    "field_key": field_key,
                    "type": "text",
                    "name": "",
                    "id": "",
                    "label": element.get("text", ""),
                    "required": False,
                    "placeholder": "",
                    "aria_label": "",
                    "ocr_suggested": True,  # Mark as OCR-suggested
                    "coordinates": element.get("coordinates"),  # For filling
                })
                break
    
    return fields


def show_ocr_preview(fields: List[Dict[str, Any]]) -> str:
    """
    Generate a preview message for OCR-detected fields.
    
    Args:
        fields: List of suggested fields
    
    Returns:
        Preview message string
    """
    if not fields:
        return "No form fields detected."
    
    preview = "I detected these form fields:\n"
    for field in fields:
        label = field.get("label") or field.get("field_key", "Unknown")
        preview += f"- {label}\n"
    
    preview += "\nShould I fill these fields? (This is a preview - I'll ask for values if not saved)"
    return preview

