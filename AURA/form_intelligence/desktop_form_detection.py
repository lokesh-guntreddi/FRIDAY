"""
Desktop Form Detection - UIA-Based Field Detection

Uses Windows UI Automation (UIA) for desktop application forms.
UIA only, no OCR unless UIA unavailable.
"""

import logging
from typing import List, Dict, Optional, Any, TYPE_CHECKING

if TYPE_CHECKING:
    try:
        from pywinauto import Application
    except ImportError:
        Application = None

try:
    import pywinauto
    from pywinauto import Application
    UIA_AVAILABLE = True
except ImportError:
    UIA_AVAILABLE = False
    Application = None  # Type stub for when pywinauto is not available
    logging.warning("[FORM DETECTION] pywinauto not available, UIA detection disabled")


def detect_desktop_form_fields(window_title: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Detect form fields using Windows UI Automation (UIA).
    
    Args:
        window_title: Window title to target (optional, uses active window if None)
    
    Returns:
        List of field dictionaries with same structure as browser_form_detection
    """
    fields = []
    
    if not UIA_AVAILABLE:
        logging.warning("[FORM DETECTION] UIA not available, cannot detect desktop forms")
        return fields
    
    try:
        # Get active window or specified window
        app = _get_active_application(window_title)
        if app is None:
            logging.warning("[FORM DETECTION] No active application found")
            return fields
        
        # Find all text input controls
        text_boxes = app.descendants(control_type="Edit")
        
        for text_box in text_boxes:
            try:
                field_info = _extract_uia_field_info(text_box)
                if field_info:
                    fields.append(field_info)
            except Exception as e:
                logging.debug(f"[FORM DETECTION] Error extracting UIA field info: {e}")
                continue
        
        logging.info(f"[FORM DETECTION] Detected {len(fields)} form fields via UIA")
        return fields
        
    except Exception as e:
        logging.error(f"[FORM DETECTION ERROR] Desktop form detection failed: {e}")
        return fields


def _extract_uia_field_info(text_box) -> Optional[Dict[str, Any]]:
    """Extract field information from a UIA TextBox control."""
    try:
        # Get basic properties
        automation_id = text_box.element_info.automation_id or ""
        name = text_box.element_info.name or ""
        
        # Try to find associated label
        label_text = _get_uia_label(text_box)
        
        # Determine field key
        field_key = _determine_field_key(
            name, automation_id, label_text, "", "", "text"
        )
        
        if not field_key:
            return None
        
        return {
            "field_key": field_key,
            "type": "text",  # UIA doesn't expose input type directly
            "name": name,
            "id": automation_id,
            "label": label_text,
            "required": False,  # UIA doesn't expose required state easily
            "placeholder": "",
            "aria_label": name,
        }
    except Exception as e:
        logging.debug(f"[FORM DETECTION] Error extracting UIA field info: {e}")
        return None


def _get_uia_label(text_box) -> str:
    """Get associated label text for a UIA TextBox."""
    try:
        # Try to find label control nearby
        # UIA structure: Label is usually a sibling or parent
        parent = text_box.parent()
        if parent:
            # Look for Text controls (labels) in parent
            labels = parent.descendants(control_type="Text")
            for label in labels:
                label_text = label.element_info.name
                if label_text and len(label_text) > 0:
                    return label_text
    except Exception:
        pass
    
    return ""


def _determine_field_key(
    name: str, field_id: str, label: str, placeholder: str, aria_label: str, field_type: str
) -> str:
    """
    Determine normalized field key from various attributes.
    
    Returns normalized key like "email", "name", "phone", etc.
    (Same logic as browser_form_detection)
    """
    # Combine all text sources
    all_text = " ".join([name, field_id, label, placeholder, aria_label]).lower()
    
    # Field type hints
    if field_type in ["email", "text"]:
        if any(keyword in all_text for keyword in ["email", "e-mail", "mail"]):
            return "email"
        elif any(keyword in all_text for keyword in ["name", "full name", "first name", "last name"]):
            if "first" in all_text:
                return "first_name"
            elif "last" in all_text:
                return "last_name"
            return "name"
        elif any(keyword in all_text for keyword in ["phone", "mobile", "tel", "contact"]):
            return "phone"
        elif any(keyword in all_text for keyword in ["address", "street", "location"]):
            return "address"
        elif any(keyword in all_text for keyword in ["city"]):
            return "city"
        elif any(keyword in all_text for keyword in ["state", "province"]):
            return "state"
        elif any(keyword in all_text for keyword in ["zip", "postal", "pincode"]):
            return "zip"
        elif any(keyword in all_text for keyword in ["country"]):
            return "country"
        elif any(keyword in all_text for keyword in ["company", "organization"]):
            return "company"
        elif any(keyword in all_text for keyword in ["college", "university", "school"]):
            return "college"
        elif any(keyword in all_text for keyword in ["linkedin"]):
            return "linkedin_url"
        elif any(keyword in all_text for keyword in ["github"]):
            return "github_url"
        elif any(keyword in all_text for keyword in ["website", "url"]):
            return "website"
    
    # Use name or id if available
    if name:
        return name.lower().replace(" ", "_")
    if field_id:
        return field_id.lower().replace(" ", "_")
    
    # Use label if nothing else
    if label:
        return label.lower().replace(" ", "_").replace(":", "").strip()
    
    return ""


def _get_active_application(window_title: Optional[str] = None) -> Optional[Any]:
    """Get active application using UIA."""
    try:
        if window_title:
            # Connect to specific window
            app = Application(backend="uia").connect(title_re=window_title)
        else:
            # Connect to active window
            import win32gui
            hwnd = win32gui.GetForegroundWindow()
            app = Application(backend="uia").connect(handle=hwnd)
        
        return app
    except Exception as e:
        logging.debug(f"[FORM DETECTION] Could not get active application: {e}")
        return None

