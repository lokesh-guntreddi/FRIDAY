"""
Browser Form Detection - DOM-Based Field Extraction

Uses DOM to extract form fields (PRIMARY method - 90% of value).
No OCR, no visual guessing.
"""

import logging
from typing import List, Dict, Optional, Any

try:
    from playwright.sync_api import sync_playwright, Page, Browser
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logging.warning("[FORM DETECTION] Playwright not available, browser form detection disabled")

try:
    import pywinauto
    from pywinauto import Application
    UIA_AVAILABLE = True
except ImportError:
    UIA_AVAILABLE = False
    logging.warning("[FORM DETECTION] pywinauto not available, UIA detection disabled")


def detect_browser_form_fields(page: Optional[Any] = None) -> List[Dict[str, Any]]:
    """
    Detect form fields using DOM (browser-first approach).
    
    Args:
        page: Playwright Page object (optional, will try to get active browser)
    
    Returns:
        List of field dictionaries with:
        {
            "field_key": str,  # Normalized field identifier
            "type": str,       # Input type (email, text, tel, etc.)
            "name": str,       # Field name attribute
            "id": str,         # Field ID attribute
            "label": str,      # Associated label text
            "required": bool,  # Is field required?
            "placeholder": str, # Placeholder text
            "aria_label": str,  # ARIA label
        }
    """
    fields = []
    
    if not PLAYWRIGHT_AVAILABLE:
        logging.warning("[FORM DETECTION] Playwright not available, cannot detect browser forms")
        return fields
    
    try:
        # Try to get active browser/page if not provided
        if page is None:
            page = _get_active_browser_page()
            if page is None:
                logging.warning("[FORM DETECTION] No active browser page found")
                return fields
        
        # Wait a moment for page to be ready (if needed)
        try:
            page.wait_for_load_state("domcontentloaded", timeout=2000)
        except:
            pass  # Continue even if timeout - page might already be loaded
        
        # Find all input fields
        try:
            inputs = page.query_selector_all("input, textarea, select")
        except Exception as e:
            logging.error(f"[FORM DETECTION] Error querying DOM: {e}")
            import traceback
            logging.error(traceback.format_exc())
            return fields
        
        for input_elem in inputs:
            try:
                field_info = _extract_field_info(input_elem, page)
                if field_info:
                    fields.append(field_info)
            except Exception as e:
                logging.debug(f"[FORM DETECTION] Error extracting field info: {e}")
                continue
        
        logging.info(f"[FORM DETECTION] Detected {len(fields)} form fields via DOM")
        return fields
        
    except Exception as e:
        logging.error(f"[FORM DETECTION ERROR] Browser form detection failed: {e}")
        import traceback
        logging.error(traceback.format_exc())
        return fields


def _extract_field_info(input_elem, page: Any) -> Optional[Dict[str, Any]]:
    """Extract field information from a DOM element."""
    try:
        # Get basic attributes
        field_type = input_elem.get_attribute("type") or "text"
        field_name = input_elem.get_attribute("name") or ""
        field_id = input_elem.get_attribute("id") or ""
        placeholder = input_elem.get_attribute("placeholder") or ""
        aria_label = input_elem.get_attribute("aria-label") or ""
        required = input_elem.get_attribute("required") is not None
        
        # Get associated label
        label_text = _get_label_text(input_elem, page)
        
        # Determine field key (normalized identifier)
        field_key = _determine_field_key(
            field_name, field_id, label_text, placeholder, aria_label, field_type
        )
        
        if not field_key:
            return None
        
        return {
            "field_key": field_key,
            "type": field_type,
            "name": field_name,
            "id": field_id,
            "label": label_text,
            "required": required,
            "placeholder": placeholder,
            "aria_label": aria_label,
        }
    except Exception as e:
        logging.debug(f"[FORM DETECTION] Error extracting field info: {e}")
        return None


def _get_label_text(input_elem, page: Any) -> str:
    """Get associated label text for an input element."""
    try:
        # Try to find label by "for" attribute
        field_id = input_elem.get_attribute("id")
        if field_id:
            label = page.query_selector(f'label[for="{field_id}"]')
            if label:
                return label.inner_text().strip()
        
        # Try to find parent label
        parent = input_elem.evaluate_handle("el => el.parentElement")
        if parent:
            parent_tag = parent.evaluate("el => el.tagName")
            if parent_tag and parent_tag.lower() == "label":
                return parent.inner_text().strip()
        
        # Try aria-labelledby
        aria_labelledby = input_elem.get_attribute("aria-labelledby")
        if aria_labelledby:
            label_elem = page.query_selector(f"#{aria_labelledby}")
            if label_elem:
                return label_elem.inner_text().strip()
        
        return ""
    except Exception:
        return ""


def _determine_field_key(
    name: str, field_id: str, label: str, placeholder: str, aria_label: str, field_type: str
) -> str:
    """
    Determine normalized field key from various attributes.
    
    Returns normalized key like "email", "name", "phone", etc.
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


# Global Playwright instance to keep connection alive
_playwright_instance = None
_browser_connection = None

def _get_active_browser_page() -> Optional[Any]:
    """
    Try to get active browser page via CDP (Chrome DevTools Protocol).
    
    This connects to Chrome if it's running with remote debugging enabled.
    Chrome must be launched with: --remote-debugging-port=9222
    
    Uses a persistent connection to avoid "Event loop is closed" errors.
    """
    global _playwright_instance, _browser_connection
    
    if not PLAYWRIGHT_AVAILABLE:
        return None
    
    try:
        from playwright.sync_api import sync_playwright
        from session import SESSION
        
        # Check if we're in a browser context
        active_app = SESSION.get("app", "").lower()
        if active_app not in ["chrome", "edge", "brave"]:
            logging.debug("[FORM DETECTION] Not in browser context")
            return None
        
        # Try to connect to Chrome via CDP
        # Default CDP port is 9222
        cdp_port = 9222
        
        # Initialize Playwright instance if not already done
        if _playwright_instance is None:
            try:
                _playwright_instance = sync_playwright().start()
                logging.debug("[FORM DETECTION] Started Playwright instance")
            except Exception as e:
                logging.debug(f"[FORM DETECTION] Failed to start Playwright: {e}")
                return None
        
        # Connect to browser (reuse connection if available)
        if _browser_connection is None:
            try:
                logging.info(f"[FORM DETECTION] Attempting to connect to Chrome via CDP on port {cdp_port}...")
                # Use 127.0.0.1 instead of localhost to force IPv4 (Chrome CDP listens on IPv4)
                # localhost can resolve to IPv6 (::1) which Chrome may not be listening on
                cdp_url = f"http://127.0.0.1:{cdp_port}"
                logging.info(f"[FORM DETECTION] Connecting to: {cdp_url}")
                _browser_connection = _playwright_instance.chromium.connect_over_cdp(cdp_url)
                logging.info("[FORM DETECTION] Successfully connected to browser via CDP")
            except Exception as e:
                logging.warning(f"[FORM DETECTION] CDP connection failed (Chrome may not be running with --remote-debugging-port={cdp_port}): {e}")
                import traceback
                logging.debug(traceback.format_exc())
                # Try alternative: check if Chrome is actually running with CDP
                try:
                    import requests
                    test_url = f"http://127.0.0.1:{cdp_port}/json"
                    response = requests.get(test_url, timeout=2)
                    if response.status_code == 200:
                        logging.info(f"[FORM DETECTION] CDP endpoint is accessible, but Playwright connection failed. Retrying with explicit IPv4...")
                        # Retry with explicit IPv4
                        _browser_connection = _playwright_instance.chromium.connect_over_cdp(f"http://127.0.0.1:{cdp_port}")
                        logging.info("[FORM DETECTION] Successfully connected on retry")
                    else:
                        logging.warning(f"[FORM DETECTION] CDP endpoint returned status {response.status_code}")
                except Exception as retry_error:
                    logging.debug(f"[FORM DETECTION] CDP endpoint test failed: {retry_error}")
                return None
        
        # Get all contexts (tabs)
        try:
            # Verify connection is still alive
            try:
                contexts = _browser_connection.contexts
            except Exception as conn_error:
                # Connection is dead, reset it
                logging.warning(f"[FORM DETECTION] Browser connection is dead, resetting: {conn_error}")
                _browser_connection = None
                # Try to reconnect (use IPv4 explicitly)
                try:
                    _browser_connection = _playwright_instance.chromium.connect_over_cdp(f"http://127.0.0.1:{cdp_port}")
                    contexts = _browser_connection.contexts
                except Exception as reconnect_error:
                    logging.debug(f"[FORM DETECTION] Reconnection failed: {reconnect_error}")
                    return None
            
            if not contexts:
                logging.debug("[FORM DETECTION] No browser contexts found")
                return None
            
            # Get the active context (usually the first one, or we can try to find the active tab)
            # For now, use the first context
            context = contexts[0]
            
            # Get pages in this context
            pages = context.pages
            if not pages:
                logging.debug("[FORM DETECTION] No pages found in context")
                return None
            
            # Use the first page (active tab)
            # TODO: Could improve by finding the actually active tab
            page = pages[0]
            
            # Verify page is still valid by checking URL
            try:
                _ = page.url  # This will raise if page is closed
            except Exception as page_error:
                logging.warning(f"[FORM DETECTION] Page is closed/invalid, getting fresh page: {page_error}")
                # Try to get a fresh page
                pages = context.pages
                if pages:
                    page = pages[0]
                else:
                    return None
            
            logging.info(f"[FORM DETECTION] Connected to browser via CDP, found {len(pages)} page(s)")
            logging.info(f"[FORM DETECTION] Active page URL: {page.url}")
            return page
            
        except Exception as e:
            # Connection might be stale, reset it
            logging.warning(f"[FORM DETECTION] Error accessing browser contexts, resetting connection: {e}")
            _browser_connection = None
            return None
                
    except Exception as e:
        logging.debug(f"[FORM DETECTION] Error getting browser page: {e}")
        import traceback
        logging.debug(traceback.format_exc())
        return None

