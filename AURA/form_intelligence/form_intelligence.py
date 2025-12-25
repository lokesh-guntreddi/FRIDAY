"""
Form Intelligence - Master Orchestrator

Implements the master decision tree:
- Browser? → DOM form intelligence
- Desktop? → UIA form intelligence
- Fallback? → OCR (with preview/confirm)
"""

import logging
from typing import List, Dict, Optional, Any, Callable
from session import SESSION

from .profile_store import get_profile_store
from .browser_form_detection import detect_browser_form_fields
from .desktop_form_detection import detect_desktop_form_fields
from .ocr_fallback import ocr_form_fallback, show_ocr_preview
from .field_resolution import resolve_and_fill_field, verify_field
from form_hardening.semantic_resolver import resolve_semantic_field
from form_hardening.blocked_fields import is_blocked_field
from form_hardening.ask_gate import collect_missing_fields
from form_hardening.form_mode import enter_form_mode, exit_form_mode, form_mode_active


def should_use_ocr(is_browser: bool, dom_accessible: bool, force_vision: bool = False) -> bool:
    """
    HARD DOM-FIRST GATE: Determine if OCR should be used.
    
    OCR is allowed ONLY when:
    - Not a browser OR
    - DOM explicitly failed (not accessible) OR
    - User explicitly requests vision analysis
    
    Args:
        is_browser: Whether we're in a browser context
        dom_accessible: Whether DOM is accessible
        force_vision: User explicitly requested vision analysis
    
    Returns:
        True if OCR should be used, False otherwise
    """
    if force_vision:
        return True
    
    if is_browser and dom_accessible:
        # Browser with DOM available - NEVER use OCR
        return False
    
    # OCR allowed only if: not browser OR DOM not accessible
    return not is_browser or not dom_accessible


def fill_form_intelligently(
    ask_user_callback: Optional[Callable[[str], str]] = None,
    fill_callback: Optional[Callable[[str, str], bool]] = None,
    confirm_callback: Optional[Callable[[str], bool]] = None,
    force_vision: bool = False,
) -> Dict[str, Any]:
    """
    Master function to intelligently fill forms.
    
    ENFORCES: DOM > UIA > OCR (OCR last, optional, never for browsers with DOM)
    
    Args:
        ask_user_callback: Function to ask user for value (field_name) -> value
        fill_callback: Function to fill field (field_key, value) -> bool
        confirm_callback: Function to confirm action (message) -> bool
        force_vision: Force OCR even if DOM is available (user explicitly requested)
    
    Returns:
        {
            "success": bool,
            "fields_filled": int,
            "fields_auto_filled": int,
            "fields_asked": int,
            "fields_blocked": int,
            "message": str,
            "source": str,  # DOM | UIA | OCR | NONE
            "ocr_used": bool,
            "failure_reason": Optional[str]
        }
    """
    profile = get_profile_store()
    # Safely get app and site, handle None values
    app_value = SESSION.get("app") or ""
    site_value = SESSION.get("site") or ""
    active_app = app_value.lower() if isinstance(app_value, str) else ""
    active_site = site_value.lower() if isinstance(site_value, str) else ""
    # Fallback to active window to infer browser context if SESSION is empty
    try:
        from smart_click import get_active_window_info
        win = get_active_window_info()
        if win:
            title = (win.get("title") or "").lower()
            if not active_app and ("chrome" in title or win.get("is_browser")):
                active_app = "chrome"
    except Exception:
        pass
    
    # Determine if we're in a browser
    is_browser = active_app in ["chrome", "firefox", "edge", "browser"] or "browser" in active_app
    
    fields: List[Dict[str, Any]] = []
    source = "NONE"
    ocr_used = False
    dom_accessible = False
    semantic_cache: Dict[str, Optional[str]] = {}
    asked_semantics = set()
    filled_semantics = set()
    blocked_sensitive = 0
    skipped_unasked = 0
    failed_validation = 0
    asked_and_filled = 0
    
    logging.info("=" * 60)
    logging.info("[FORM PIPELINE] Starting form detection")
    logging.info(f"[FORM PIPELINE] Context: App={active_app}, Site={active_site}, IsBrowser={is_browser}")
    
    # STEP 1: DOM FORM DETECTION (MANDATORY FOR BROWSERS)
    if is_browser:
        logging.info("[FORM PIPELINE] Browser detected - attempting DOM detection first")
        try:
            fields = detect_browser_form_fields()
            if fields:
                source = "DOM"
                dom_accessible = True
                logging.info(f"[FORM PIPELINE] DOM detection SUCCESS: Found {len(fields)} fields")
                logging.info(f"[FORM PIPELINE] Fields found: {[f.get('field_key', 'unknown') for f in fields]}")
            else:
                logging.warning("[FORM PIPELINE] DOM detection returned no fields")
                dom_accessible = False  # DOM accessible but no fields found
        except Exception as e:
            logging.error(f"[FORM PIPELINE] DOM detection FAILED: {e}")
            import traceback
            logging.error(traceback.format_exc())
            dom_accessible = False
            fields = []
    else:
        # Desktop → UIA form intelligence (SECONDARY)
        logging.info("[FORM PIPELINE] Desktop app detected - attempting UIA detection")
        try:
            fields = detect_desktop_form_fields()
            if fields:
                source = "UIA"
                logging.info(f"[FORM PIPELINE] UIA detection SUCCESS: Found {len(fields)} fields")
            else:
                logging.warning("[FORM PIPELINE] UIA detection returned no fields")
        except Exception as e:
            logging.error(f"[FORM PIPELINE] UIA detection FAILED: {e}")
            fields = []
    
    # STEP 2: OCR FALLBACK (ONLY IF ALLOWED BY GATE)
    if not fields:
        # Check if OCR is allowed
        ocr_allowed = should_use_ocr(is_browser, dom_accessible, force_vision)
        
        if ocr_allowed:
            logging.info("[FORM PIPELINE] No fields via DOM/UIA, OCR allowed - trying OCR fallback")
            ocr_used = True
            try:
                # OCR with timeout protection
                ocr_result = ocr_form_fallback(
                    confirm_callback=lambda fields: confirm_callback(show_ocr_preview(fields)) if confirm_callback else False
                )
                
                # Handle OCR result (can be list, dict with status, or empty)
                if isinstance(ocr_result, dict):
                    status = ocr_result.get("status")
                    if status in ["vision_timeout", "vision_unavailable"]:
                        # OCR timed out or unavailable - don't treat as failure, just log
                        logging.warning(f"[FORM PIPELINE] OCR {status} - vision API unavailable, skipping gracefully")
                        source = "NONE"
                        fields = []  # Ensure fields is empty
                    else:
                        # Unexpected dict format
                        logging.warning(f"[FORM PIPELINE] OCR returned unexpected dict: {ocr_result}")
                        fields = []
                elif isinstance(ocr_result, list):
                    fields = ocr_result
                    if fields:
                        source = "OCR"
                        logging.info(f"[FORM PIPELINE] OCR detection SUCCESS: Found {len(fields)} fields")
                    else:
                        logging.info("[FORM PIPELINE] OCR returned empty list")
                else:
                    # Unexpected type
                    logging.warning(f"[FORM PIPELINE] OCR returned unexpected type: {type(ocr_result)}")
                    fields = []
            except Exception as e:
                error_str = str(e).lower()
                if "timeout" in error_str or "read timeout" in error_str:
                    logging.warning("[FORM PIPELINE] OCR timeout - vision API took too long, skipping gracefully")
                    source = "NONE"
                else:
                    logging.error(f"[FORM PIPELINE] OCR fallback FAILED: {e}")
        else:
            logging.info("[FORM PIPELINE] OCR BLOCKED - Browser with DOM available, skipping OCR")
    
    # STEP 3: HONEST FAILURE CLASSIFICATION
    if not fields:
        failure_reason = "NO_FORM_DETECTED"
        user_message = "I couldn't detect any form fields on this page."
        
        if is_browser and not dom_accessible:
            failure_reason = "DOM_NOT_ACCESSIBLE"
            user_message = (
                "I couldn't connect to Chrome for form detection. "
                "Please launch Chrome with remote debugging enabled: "
                "Close Chrome, then run: "
                "chrome.exe --remote-debugging-port=9222"
            )
        elif is_browser and dom_accessible:
            failure_reason = "NO_FIELDS_IN_DOM"
            user_message = "I couldn't find any form fields on this page."
        elif not is_browser:
            failure_reason = "NO_FIELDS_VIA_UIA_OR_OCR"
            user_message = "I couldn't detect any form fields in this application."
        
        logging.warning(f"[FORM PIPELINE] FAILURE: {failure_reason}")
        logging.info("=" * 60)
        
        return {
            "success": False,
            "fields_filled": 0,
            "fields_auto_filled": 0,
            "fields_asked": 0,
            "fields_blocked": 0,
            "message": user_message,
            "source": source,
            "ocr_used": ocr_used,
            "failure_reason": failure_reason
        }
    
    # STEP 4: PROCESS EACH FIELD (PROFILE-BASED FILLING)
    logging.info(f"[FORM PIPELINE] Processing {len(fields)} detected fields")
    fields_filled = 0
    fields_auto_filled = 0
    fields_asked = 0
    fields_blocked = 0
    fields_verified = 0
    
    for field_info in fields:
        try:
            # Skip OCR-suggested fields that weren't confirmed
            if field_info.get("ocr_suggested") and not field_info.get("confirmed"):
                logging.debug(f"[FORM PIPELINE] Skipping unconfirmed OCR field: {field_info.get('field_key')}")
                continue
            
            raw_key = field_info.get("field_key") or field_info.get("name") or ""
            semantic_key = semantic_cache.get(raw_key)
            if semantic_key is None:
                semantic_key = resolve_semantic_field(raw_key)
                semantic_cache[raw_key] = semantic_key
            logging.info(f"[FORM HARDENING] Raw Field: {raw_key}, Semantic Field: {semantic_key}")
            
            # Block sensitive fields
            if semantic_key and is_blocked_field(semantic_key):
                fields_blocked += 1
                blocked_sensitive += 1
                logging.info("[FORM HARDENING] Action Taken: BLOCKED_SENSITIVE | Reason: sensitive field")
                continue

            # If semantic meaning is unclear, skip safely
            if semantic_key is None:
                skipped_unasked += 1
                logging.info("[FORM HARDENING] Action Taken: SKIPPED_UNASKED | Reason: Unresolved semantic")
                continue
            
            # Create a wrapper callback that captures field_info for this specific field
            current_field_info = field_info.copy()
            original_callback = fill_callback or _default_fill_callback
            
            def wrapped_callback(field_key: str, value: str):
                """Wrapper that provides field_info to callback if it accepts 3 params."""
                try:
                    return original_callback(field_key, value, current_field_info)
                except TypeError:
                    return original_callback(field_key, value)
            
            # Decide how to fill
            if semantic_key in filled_semantics:
                result = resolve_and_fill_field(
                    field_info,
                    fill_callback=wrapped_callback,
                    ask_user_callback=None,
                    verify_callback=lambda key: verify_field(key),
                )
            elif profile.exists(semantic_key):
                result = resolve_and_fill_field(
                    field_info,
                    fill_callback=wrapped_callback,
                    ask_user_callback=None,
                    verify_callback=lambda key: verify_field(key),
                )
                filled_semantics.add(semantic_key)
            else:
                # Ask gate: allow at most 2 asks per form
                if len(asked_semantics) >= 2 or ask_user_callback is None:
                    skipped_unasked += 1
                    result = {
                        "success": False,
                        "auto_filled": False,
                        "stored": False,
                        "blocked": False,
                        "validation": "skipped",
                        "message": "Skipped asking (limit reached or no ask callback)"
                    }
                else:
                    prompt_name = semantic_key.replace("_", " ")
                    try:
                        if not form_mode_active():
                            enter_form_mode()
                        user_value = ask_user_callback(prompt_name)
                    finally:
                        exit_form_mode()
                    if not user_value or not str(user_value).strip():
                        skipped_unasked += 1
                        result = {
                            "success": False,
                            "auto_filled": False,
                            "stored": False,
                            "blocked": False,
                            "validation": "skipped",
                            "message": f"No value provided for {prompt_name}"
                        }
                    else:
                        asked_semantics.add(semantic_key)
                        result = resolve_and_fill_field(
                            field_info,
                            fill_callback=wrapped_callback,
                            ask_user_callback=None,
                            verify_callback=lambda key: verify_field(key),
                        )
                        asked_and_filled += 1
                        filled_semantics.add(semantic_key)
            
            # Log result (DO NOT log actual user data)
            field_key = field_info.get("field_key", "unknown")
            logging.info(
                f"[FORM PIPELINE] Field: {field_key}, "
                f"Source: {source}, "
                f"Auto-filled: {result.get('auto_filled', False)}, "
                f"Stored: {result.get('stored', False)}, "
                f"Blocked: {result.get('blocked', False)}, "
                f"Validation: {result.get('validation', 'unknown')}, "
                f"Success: {result.get('success', False)}"
            )
            
            # Count results
            if result.get("success"):
                fields_filled += 1
                if result.get("auto_filled"):
                    fields_auto_filled += 1
                else:
                    fields_asked += 1
                if result.get("validation") == "success":
                    fields_verified += 1
                else:
                    failed_validation += 1
            elif result.get("blocked"):
                fields_blocked += 1
            else:
                skipped_unasked += 1
            
            logging.info(
                f"[FORM HARDENING] Raw Field: {raw_key} | Semantic Field: {semantic_key} | "
                f"Action Taken: {'FILLED' if result.get('success') else 'SKIPPED'} | "
                f"Reason: {result.get('message', '')} | "
                f"Verification Result: {result.get('validation')}"
            )

        except Exception as e:
            logging.error(f"[FORM PIPELINE] Error processing field: {e}")
            import traceback
            logging.error(traceback.format_exc())
            continue
    
    # STEP 5: HONEST SUCCESS CLASSIFICATION
    success = fields_filled > 0 and fields_verified > 0
    
    if fields_filled == 0:
        message = "I couldn't detect any form fields on this page."
        failure_reason = "NO_FIELDS_FILLED"
    elif fields_verified == 0:
        message = f"Attempted to fill {fields_filled} field(s), but verification failed."
        failure_reason = "VERIFICATION_FAILED"
        success = False
    else:
        message = (
            "Form Summary:\n"
            f"- Auto-filled: {fields_auto_filled}\n"
            f"- Asked & filled: {asked_and_filled}\n"
            f"- Blocked (sensitive): {blocked_sensitive}\n"
            f"- Skipped (unclear): {skipped_unasked}\n"
            f"- Failed validation: {failed_validation}"
        )
        failure_reason = None
    
    logging.info("=" * 60)
    logging.info(f"[FORM PIPELINE] RESULT: Success={success}, FieldsFilled={fields_filled}, FieldsVerified={fields_verified}")
    logging.info(f"[FORM PIPELINE] Source: {source}, OCR Used: {ocr_used}")
    if failure_reason:
        logging.info(f"[FORM PIPELINE] Failure Reason: {failure_reason}")
    logging.info("=" * 60)
    
    return {
        "success": success,
        "fields_filled": fields_filled,
        "fields_auto_filled": fields_auto_filled,
        "fields_asked": fields_asked,
        "fields_blocked": fields_blocked,
        "message": message,
        "source": source,
        "ocr_used": ocr_used,
        "failure_reason": failure_reason
    }


def _default_fill_callback(field_key: str, value: str) -> bool:
    """
    Default fill callback (placeholder).
    
    In real implementation, this would:
    - For browser: Use DOM to set input value
    - For desktop: Use UIA to set text box value
    """
    logging.warning(f"[FORM INTELLIGENCE] Default fill callback used for {field_key} (not implemented)")
    # TODO: Implement actual filling via DOM/UIA
    return False

