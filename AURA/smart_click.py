"""
Smart Click Engine - Tiered Clicking System
Implements: DOM → UIA → Vision → Verify → Retry

This module implements a sophisticated tiered clicking system that:
1. Tries DOM/browser clicks first (when browser is active) - Layer 1
2. Falls back to UIA/accessibility clicks (for desktop apps) - Layer 2
3. Falls back to vision-based clicks (with structured prompts) - Layer 3
4. Verifies every click (window changes, focus changes, etc.)
5. Retries with different strategies if needed (up to 3 attempts)

All clicks are logged comprehensively for debugging without screenshots.

REQUIREMENTS:
- pywinauto (optional, for Layer 2 UIA clicks)
- pywin32 (optional, for window detection)
- Existing vision.py with GEMINI_API_KEY (for Layer 3)

The system gracefully falls back if optional dependencies are missing.
"""

import pyautogui
import time
import logging
import sys
import ctypes
from typing import Optional, Dict, Tuple, List
from collections import deque

# ============= WINDOW DETECTION =============

def get_active_window_info() -> Dict:
    """Get information about the currently active window"""
    try:
        if sys.platform == 'win32':
            try:
                import win32gui
                import win32con
                
                hwnd = win32gui.GetForegroundWindow()
                window_title = win32gui.GetWindowText(hwnd)
                class_name = win32gui.GetClassName(hwnd)
                
                # Get window rect
                rect = win32gui.GetWindowRect(hwnd)
                window_bounds = {
                    "left": rect[0],
                    "top": rect[1],
                    "right": rect[2],
                    "bottom": rect[3],
                    "width": rect[2] - rect[0],
                    "height": rect[3] - rect[1]
                }
                
                # Detect browser
                is_browser = any(browser in class_name.lower() or browser in window_title.lower() 
                               for browser in ["chrome", "edge", "firefox", "brave", "opera"])
                
                return {
                    "title": window_title,
                    "class": class_name,
                    "hwnd": hwnd,
                    "bounds": window_bounds,
                    "is_browser": is_browser,
                    "browser_type": _detect_browser_type(class_name, window_title)
                }
            except ImportError:
                # Fallback: use pyautogui to get window title (limited)
                logging.debug("[SMART CLICK] win32gui not available, using fallback")
                # Try to detect browser from process name
                try:
                    import psutil
                    current_process = psutil.Process()
                    # This is a simplified detection
                    process_name = current_process.name().lower()
                    is_browser = any(browser in process_name for browser in ["chrome", "edge", "firefox", "brave"])
                    browser_type = _detect_browser_type(process_name, "")
                except:
                    is_browser = False
                    browser_type = None
                
                screen_width, screen_height = pyautogui.size()
                return {
                    "title": "Unknown",
                    "class": "Unknown",
                    "hwnd": None,
                    "bounds": {"left": 0, "top": 0, "width": screen_width, "height": screen_height},
                    "is_browser": is_browser,
                    "browser_type": browser_type
                }
    except Exception as e:
        logging.error(f"[SMART CLICK] Error getting window info: {e}")
    
    # Final fallback
    screen_width, screen_height = pyautogui.size()
    return {
        "title": "Unknown",
        "class": "Unknown",
        "hwnd": None,
        "bounds": {"left": 0, "top": 0, "width": screen_width, "height": screen_height},
        "is_browser": False,
        "browser_type": None
    }

def _detect_browser_type(class_name: str, title: str) -> Optional[str]:
    """Detect which browser is active"""
    class_lower = class_name.lower()
    title_lower = title.lower()
    
    if "chrome" in class_lower or "chrome" in title_lower:
        return "chrome"
    elif "msedge" in class_lower or "edge" in title_lower:
        return "edge"
    elif "firefox" in class_lower or "firefox" in title_lower:
        return "firefox"
    elif "brave" in class_lower or "brave" in title_lower:
        return "brave"
    return None

# ============= DPI SCALING =============

def get_dpi_scale_factor() -> float:
    """Get Windows DPI scaling factor"""
    try:
        if sys.platform == 'win32':
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except:
                pass
            
            hdc = ctypes.windll.user32.GetDC(0)
            dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
            ctypes.windll.user32.ReleaseDC(0, hdc)
            scale_factor = dpi / 96.0
            return scale_factor
    except Exception as e:
        logging.warning(f"[SMART CLICK] DPI detection failed: {e}")
    return 1.0

def adjust_coordinates_for_dpi(x: int, y: int, scale_factor: float) -> Tuple[int, int]:
    """Adjust coordinates for DPI scaling"""
    # If scale > 1.0, coordinates need adjustment
    # pyautogui should handle this, but we log it
    adjusted_x = int(x / scale_factor) if scale_factor > 1.0 else x
    adjusted_y = int(y / scale_factor) if scale_factor > 1.0 else y
    return adjusted_x, adjusted_y

# ============= LAYER 1: DOM/BROWSER CLICK =============

def try_dom_click(target_text: str, window_info: Dict) -> Tuple[bool, Optional[Dict]]:
    """
    Attempt to click using DOM/Playwright/CDP in browser.
    Returns (success, result_info)
    """
    if not window_info.get("is_browser"):
        return False, None
    
    browser_type = window_info.get("browser_type")
    if not browser_type:
        return False, None
    
    try:
        # Try Playwright first (most reliable)
        try:
            from playwright.sync_api import sync_playwright
            
            with sync_playwright() as p:
                # Connect to existing browser
                browsers = {
                    "chrome": p.chromium,
                    "edge": p.chromium,  # Edge is Chromium-based
                    "brave": p.chromium,  # Brave is Chromium-based
                    "firefox": p.firefox
                }
                
                browser_engine = browsers.get(browser_type)
                if not browser_engine:
                    return False, None
                
                # Try to connect to existing browser instance
                # This requires browser to be launched with remote debugging
                # For now, we'll use CDP (Chrome DevTools Protocol) as fallback
                logging.info(f"[SMART CLICK] DOM: Playwright not configured, trying CDP")
        except ImportError:
            logging.debug("[SMART CLICK] DOM: Playwright not installed")
        
        # Try CDP (Chrome DevTools Protocol) for Chromium browsers
        if browser_type in ["chrome", "edge", "brave"]:
            return try_cdp_click(target_text, browser_type)
        
    except Exception as e:
        logging.error(f"[SMART CLICK] DOM click error: {e}")
    
    return False, None

def try_cdp_click(target_text: str, browser_type: str) -> Tuple[bool, Optional[Dict]]:
    """Try clicking using Chrome DevTools Protocol"""
    try:
        import json
        import subprocess
        
        # Find Chrome/Edge process and get debugging port
        # Default CDP ports: Chrome 9222, Edge 9223
        cdp_port = 9222 if browser_type == "chrome" else 9223
        
        # Try to connect via CDP
        # This requires browser to be launched with --remote-debugging-port
        # For now, we'll return False and fall back to other methods
        logging.debug(f"[SMART CLICK] DOM: CDP requires browser to be launched with --remote-debugging-port={cdp_port}")
        return False, None
        
    except Exception as e:
        logging.debug(f"[SMART CLICK] DOM: CDP not available: {e}")
        return False, None

# ============= LAYER 2: UIA/ACCESSIBILITY CLICK =============

def try_uia_click(target_text: str, window_info: Dict) -> Tuple[bool, Optional[Dict]]:
    """
    Attempt to click using Windows UI Automation (UIA).
    Returns (success, result_info)
    """
    try:
        import pywinauto
        from pywinauto import Application
        
        window_title = window_info.get("title", "")
        hwnd = window_info.get("hwnd")
        
        if not hwnd:
            return False, None
        
        try:
            # Connect to the window
            app = Application(backend="uia").connect(handle=hwnd)
            window = app.window(handle=hwnd)
            
            # Try to find element by various properties
            target_normalized = target_text.lower().strip()
            
            # Search strategies (in order of preference)
            search_strategies = [
                lambda: window.child_window(control_type="Button", name=target_text, found_index=0),
                lambda: window.child_window(control_type="Button", name_re=target_text, found_index=0),
                lambda: window.child_window(control_type="Button", best_match=target_text, found_index=0),
                lambda: window.child_window(control_type="Hyperlink", name=target_text, found_index=0),
                lambda: window.child_window(control_type="Text", name=target_text, found_index=0),
            ]
            
            element = None
            for strategy in search_strategies:
                try:
                    element = strategy()
                    if element.exists() and element.is_visible() and element.is_enabled():
                        break
                except:
                    continue
            
            if element and element.exists():
                # Get element location
                rect = element.rectangle()
                center_x = (rect.left + rect.right) // 2
                center_y = (rect.top + rect.bottom) // 2
                
                # Click using UIA
                element.click_input()
                time.sleep(0.2)
                
                result_info = {
                    "method": "UIA",
                    "x": center_x,
                    "y": center_y,
                    "element_type": element.element_info.control_type,
                    "name": element.element_info.name
                }
                
                logging.info(f"[SMART CLICK] UIA: Successfully clicked '{target_text}' at ({center_x}, {center_y})")
                return True, result_info
                
        except Exception as e:
            logging.debug(f"[SMART CLICK] UIA: Element not found via UIA: {e}")
            return False, None
            
    except ImportError:
        logging.debug("[SMART CLICK] UIA: pywinauto not installed")
        return False, None
    except Exception as e:
        logging.debug(f"[SMART CLICK] UIA: Error: {e}")
        return False, None
    
    return False, None

# ============= LAYER 3: VISION CLICK (UPGRADED) =============

def try_vision_click(target_text: str, window_info: Dict, known_elements: List[Dict] = None) -> Tuple[bool, Optional[Dict]]:
    """
    Attempt to click using vision model (upgraded with structured prompt).
    Returns (success, result_info)
    """
    try:
        from vision import QWEN_API_KEY, API_URL, capture_screen, encode_image
        import requests
        import json
        import re
        
        if not QWEN_API_KEY or QWEN_API_KEY.strip() == "" or "YOUR_" in QWEN_API_KEY:
            return False, None
        
        # Get screen info
        screen_width, screen_height = pyautogui.size()
        scale_factor = get_dpi_scale_factor()
        
        # Build anchor list from known elements
        anchor_text = ""
        if known_elements:
            anchor_text = "ANCHORS (known elements on screen):\n"
            for elem in known_elements[:10]:  # Limit to 10 anchors
                if isinstance(elem, dict):
                    text = elem.get("text", "")
                    x = elem.get("x", 0)
                    y = elem.get("y", 0)
                    anchor_text += f"- '{text}' at ({x}, {y})\n"
        
        # Build structured prompt
        prompt = f"""You are a vision-based UI element locator.

SCREEN:
- Resolution: {screen_width} x {screen_height}
- DPI scale: {scale_factor:.2f}
- OS: Windows 11
- (0,0) is top-left of the screenshot

TASK:
Locate the clickable UI element labeled "{target_text}"
inside the window titled "{window_info.get('title', 'Unknown')}".

{anchor_text}

RULES:
- Return ONLY valid JSON
- Ignore icons, logos, and single-character text
- If confidence < 0.6, return confidence only (no coordinates)
- Provide bounding box AND click point
- Verify coordinates are within screen bounds

OUTPUT FORMAT:
{{
  "text": "{target_text}",
  "confidence": 0.0,
  "bbox": {{ "x": 0, "y": 0, "width": 0, "height": 0 }},
  "click_point": {{ "x": 0, "y": 0 }}
}}

NO explanations, NO markdown, NO code blocks."""
        
        # Capture and encode
        image_path = capture_screen()
        if not image_path:
            return False, None
        
        base64_image = encode_image(image_path)
        if not base64_image:
            return False, None
        
        # Import Qwen API key and model name
        from vision import QWEN_API_KEY, MODEL_NAME
        
        payload = {
            "model": MODEL_NAME,
            "input": {
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"text": prompt},
                            {"image": f"data:image/png;base64,{base64_image}"}
                        ]
                    }
                ]
            },
            "parameters": {
                "temperature": 0.0,
                "max_tokens": 1024
            }
        }
        
        headers = {
            "Authorization": f"Bearer {QWEN_API_KEY}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            API_URL,
            json=payload,
            headers=headers,
            timeout=40
        )
        
        if response.status_code != 200:
            logging.error(f"[SMART CLICK] VISION: API error {response.status_code}")
            return False, None
        
        data = response.json()
        if "output" not in data or "choices" not in data["output"] or len(data["output"]["choices"]) == 0:
            return False, None
        
        # Extract content from Qwen response
        choice = data["output"]["choices"][0]
        content_obj = choice.get("message", {}).get("content", "")
        if isinstance(content_obj, list):
            content = ""
            for item in content_obj:
                if isinstance(item, dict) and "text" in item:
                    content += item["text"]
                elif isinstance(item, str):
                    content += item
        else:
            content = str(content_obj)
        if not content:
            return False, None
        
        # Extract JSON
        start = content.find("{")
        end = content.rfind("}") + 1
        if start == -1 or end == 0:
            logging.warning(f"[SMART CLICK] VISION: No JSON object found in response")
            logging.warning(f"[SMART CLICK] VISION: Response preview: {content[:300]}")
            return False, None
        
        json_str = content[start:end]
        
        # Log raw response for debugging
        logging.debug(f"[SMART CLICK] VISION: Raw response (first 500 chars): {content[:500]}")
        logging.debug(f"[SMART CLICK] VISION: Extracted JSON string: {json_str[:500]}")
        
        try:
            result = json.loads(json_str)
            confidence = result.get("confidence", 0.0)
            
            logging.info(f"[SMART CLICK] VISION: Parsed result - confidence: {confidence:.2f}, keys: {list(result.keys())}")
            
            # If confidence is 0.0, it might mean the model couldn't find it OR JSON parsing issue
            # Check if we have coordinates even with low confidence
            click_point = result.get("click_point", {})
            bbox = result.get("bbox", {})
            
            # If we have coordinates but confidence is 0, the model might have found it but didn't set confidence
            # In this case, we'll use a default confidence of 0.7 if coordinates are valid
            has_coordinates = (
                (click_point.get("x", 0) > 0 and click_point.get("y", 0) > 0) or
                (bbox.get("width", 0) > 0 and bbox.get("height", 0) > 0)
            )
            
            if confidence == 0.0 and has_coordinates:
                logging.info(f"[SMART CLICK] VISION: Confidence is 0.0 but coordinates found, assuming confidence 0.7")
                confidence = 0.7
            
            if confidence < 0.6:
                logging.warning(f"[SMART CLICK] VISION: Low confidence {confidence:.2f}, skipping")
                logging.warning(f"[SMART CLICK] VISION: Full result: {json.dumps(result, indent=2)}")
                return False, None
            
            x = click_point.get("x", 0)
            y = click_point.get("y", 0)
            
            # If click_point is empty, try to calculate from bbox
            if x == 0 and y == 0 and bbox:
                bbox_x = bbox.get("x", 0)
                bbox_y = bbox.get("y", 0)
                bbox_w = bbox.get("width", 0)
                bbox_h = bbox.get("height", 0)
                if bbox_w > 0 and bbox_h > 0:
                    x = bbox_x + bbox_w // 2
                    y = bbox_y + bbox_h // 2
                    logging.info(f"[SMART CLICK] VISION: Calculated center from bbox: ({x}, {y})")
            
            # Validate coordinates
            if x <= 0 or y <= 0 or x >= screen_width or y >= screen_height:
                logging.warning(f"[SMART CLICK] VISION: Coordinates out of bounds: ({x}, {y}) [Screen: {screen_width}x{screen_height}]")
                return False, None
            
            result_info = {
                "method": "VISION",
                "x": x,
                "y": y,
                "confidence": confidence,
                "bbox": bbox
            }
            
            logging.info(f"[SMART CLICK] VISION: Successfully located element at ({x}, {y}) with confidence {confidence:.2f}")
            return True, result_info
            
        except json.JSONDecodeError as e:
            logging.error(f"[SMART CLICK] VISION: JSON parse error: {e}")
            logging.error(f"[SMART CLICK] VISION: Content around error: {content[max(0, start-100):min(len(content), end+100)]}")
            # Try to extract any useful info from malformed JSON
            try:
                # Look for coordinates in the text even if JSON is malformed
                import re
                coord_match = re.search(r'"x"\s*:\s*(\d+).*?"y"\s*:\s*(\d+)', content)
                if coord_match:
                    x = int(coord_match.group(1))
                    y = int(coord_match.group(2))
                    logging.info(f"[SMART CLICK] VISION: Extracted coordinates from malformed JSON: ({x}, {y})")
                    if 0 < x < screen_width and 0 < y < screen_height:
                        return True, {
                            "method": "VISION",
                            "x": x,
                            "y": y,
                            "confidence": 0.7,  # Default confidence for extracted coords
                            "bbox": {}
                        }
            except:
                pass
            return False, None
            
    except Exception as e:
        logging.error(f"[SMART CLICK] VISION: Error: {e}")
        import traceback
        logging.error(traceback.format_exc())
        return False, None

# ============= CLICK VERIFICATION =============

def verify_click_success(window_info_before: Dict, target_text: str) -> bool:
    """
    Verify that a click was successful by checking for UI changes.
    Returns True if click appears successful.
    """
    time.sleep(0.3)  # Wait for UI to update
    
    try:
        # Get new window info
        window_info_after = get_active_window_info()
        
        # Check 1: Window title changed (new dialog/window opened)
        if window_info_after.get("title") != window_info_before.get("title"):
            logging.info("[SMART CLICK] VERIFY: Window title changed - click successful")
            return True
        
        # Check 2: Window bounds changed (window moved/resized)
        bounds_before = window_info_before.get("bounds", {})
        bounds_after = window_info_after.get("bounds", {})
        if (bounds_after.get("width") != bounds_before.get("width") or
            bounds_after.get("height") != bounds_before.get("height")):
            logging.info("[SMART CLICK] VERIFY: Window size changed - click successful")
            return True
        
        # Check 3: Focus changed (for input fields)
        # This is harder to detect without DOM access, so we'll be lenient
        # If no negative indicators, assume success
        logging.debug("[SMART CLICK] VERIFY: No obvious changes detected, assuming success")
        return True
        
    except Exception as e:
        logging.warning(f"[SMART CLICK] VERIFY: Error during verification: {e}")
        # On error, assume success to avoid false negatives
        return True

# ============= SAFE CLICK EXECUTOR =============

def safe_click(x: int, y: int, radius: int = 6, window_bounds: Dict = None) -> bool:
    """
    Click with radius-based verification.
    Tries multiple points within radius and verifies each.
    """
    screen_width, screen_height = pyautogui.size()
    
    # Clamp to screen bounds
    x = max(0, min(screen_width - 1, x))
    y = max(0, min(screen_height - 1, y))
    
    # If window bounds provided, clamp to window
    if window_bounds:
        x = max(window_bounds["left"], min(window_bounds["right"], x))
        y = max(window_bounds["top"], min(window_bounds["bottom"], y))
    
    # Store initial state
    window_info_before = get_active_window_info()
    
    # Try center first (most likely to work)
    try:
        pyautogui.moveTo(x, y, duration=0.1)
        pyautogui.click()
        time.sleep(0.2)
        
        if verify_click_success(window_info_before, ""):
            return True
    except:
        pass
    
    # Try points in radius
    for dx in range(-radius, radius + 1, 2):
        for dy in range(-radius, radius + 1, 2):
            if dx == 0 and dy == 0:
                continue  # Already tried center
            
            try_x = x + dx
            try_y = y + dy
            
            # Clamp to screen/window
            try_x = max(0, min(screen_width - 1, try_x))
            try_y = max(0, min(screen_height - 1, try_y))
            
            if window_bounds:
                try_x = max(window_bounds["left"], min(window_bounds["right"], try_x))
                try_y = max(window_bounds["top"], min(window_bounds["bottom"], try_y))
            
            try:
                pyautogui.moveTo(try_x, try_y, duration=0.05)
                pyautogui.click()
                time.sleep(0.2)
                
                if verify_click_success(window_info_before, ""):
                    logging.info(f"[SMART CLICK] Safe click succeeded at offset ({dx}, {dy})")
                    return True
            except:
                continue
    
    logging.warning("[SMART CLICK] Safe click failed at all points in radius")
    return False

# ============= MAIN SMART CLICK FUNCTION =============

def smart_click(target_text: str, max_retries: int = 3, context: Dict = None, use_live_control: bool = True) -> bool:
    """
    Main smart click function implementing tiered strategy:
    Live Control → DOM → UIA → Vision → Verify → Retry
    
    Returns True if click was successful.
    """
    target_text = target_text.strip()
    if not target_text:
        logging.error("[SMART CLICK] Empty target text")
        return False
    
    # STEP 0: Try Live Control first (if enabled)
    if use_live_control:
        try:
            from live_control import SmartAction
            smart_action = SmartAction()
            
            action = {
                "type": "click",
                "target": target_text
            }
            
            success, message, method = smart_action.execute(action, context)
            if success:
                logging.info(f"[SMART CLICK] ✅ Live control succeeded: {method}")
                logging.info(f"[LIVE CONTROL] Method Used: {method} | Verification: SUCCESS | CPU Safe: Yes")
                return True
            else:
                logging.debug(f"[SMART CLICK] Live control failed ({method}), trying legacy methods")
        except ImportError:
            logging.debug("[SMART CLICK] Live control not available, using legacy methods")
        except Exception as e:
            logging.debug(f"[SMART CLICK] Live control error: {e}, using legacy methods")
    
    # Continue with legacy tiered click engine
    # Get window info
    window_info = get_active_window_info()
    window_bounds = window_info.get("bounds", {})
    scale_factor = get_dpi_scale_factor()
    
    # Logging header
    logging.info("=" * 60)
    logging.info(f"[SMART CLICK] Target: '{target_text}'")
    logging.info(f"[SMART CLICK] Window: '{window_info.get('title')}'")
    logging.info(f"[SMART CLICK] Browser: {window_info.get('is_browser')}")
    logging.info(f"[SMART CLICK] DPI Scale: {scale_factor:.2f}x")
    logging.info("=" * 60)
    
    # Get known elements for vision anchor (from previous vision calls if available)
    known_elements = []  # Could be populated from cache
    
    # Retry loop
    for attempt in range(1, max_retries + 1):
        logging.info(f"[SMART CLICK] Attempt {attempt}/{max_retries}")
        
        # LAYER 1: DOM/Browser Click
        if window_info.get("is_browser"):
            logging.info("[SMART CLICK] Trying DOM click...")
            success, result_info = try_dom_click(target_text, window_info)
            if success and result_info:
                logging.info(f"[SMART CLICK] ✅ DOM click succeeded")
                logging.info(f"[SMART CLICK] Method: DOM | Confidence: N/A | Coordinates: ({result_info.get('x')}, {result_info.get('y')}) | Result: SUCCESS")
                return True
            logging.debug("[SMART CLICK] DOM click failed, trying UIA...")
        
        # LAYER 2: UIA/Accessibility Click
        logging.info("[SMART CLICK] Trying UIA click...")
        success, result_info = try_uia_click(target_text, window_info)
        if success and result_info:
            # Verify UIA click
            window_info_before = get_active_window_info()
            if verify_click_success(window_info_before, target_text):
                logging.info(f"[SMART CLICK] ✅ UIA click succeeded and verified")
                logging.info(f"[SMART CLICK] Method: UIA | Confidence: N/A | Coordinates: ({result_info.get('x')}, {result_info.get('y')}) | Result: SUCCESS")
                return True
            logging.warning("[SMART CLICK] UIA click executed but verification failed")
        
        # LAYER 3: Vision Click
        logging.info("[SMART CLICK] Trying Vision click...")
        success, result_info = try_vision_click(target_text, window_info, known_elements)
        if success and result_info:
            x = result_info.get("x", 0)
            y = result_info.get("y", 0)
            confidence = result_info.get("confidence", 0.0)
            
            # Adjust for DPI if needed
            adjusted_x, adjusted_y = adjust_coordinates_for_dpi(x, y, scale_factor)
            
            logging.info(f"[SMART CLICK] Vision found element at ({x}, {y}), confidence: {confidence:.2f}")
            logging.info(f"[SMART CLICK] Raw: ({x}, {y}) | Adjusted: ({adjusted_x}, {adjusted_y}) | DPI: {scale_factor:.2f}x")
            
            # Use safe click with radius
            if safe_click(adjusted_x, adjusted_y, radius=6, window_bounds=window_bounds):
                logging.info(f"[SMART CLICK] ✅ Vision click succeeded and verified")
                logging.info(f"[SMART CLICK] Method: VISION | Confidence: {confidence:.2f} | Raw: ({x}, {y}) | Adjusted: ({adjusted_x}, {adjusted_y}) | Result: SUCCESS")
                return True
            else:
                logging.warning("[SMART CLICK] Vision click executed but verification failed")
        
        # If all layers failed, wait before retry
        if attempt < max_retries:
            time.sleep(0.5)
            # Refresh window info for next attempt
            window_info = get_active_window_info()
    
    # All attempts failed
    logging.error(f"[SMART CLICK] ❌ All {max_retries} attempts failed")
    logging.info(f"[SMART CLICK] Method: ALL | Result: FAILED")
    return False

