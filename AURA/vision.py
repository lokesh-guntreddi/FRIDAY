import pyautogui
import time
import os
import base64
import requests
import json
import logging
import sys
import ctypes
from dotenv import load_dotenv
from collections import deque

# Load environment variables
load_dotenv()

# Use Desktop instead of OneDrive/Desktop for better compatibility
SCREENSHOT_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "friday_screenshot.png")

QWEN_API_KEY = os.getenv("QWEN_API_KEY")
GEMINI_API_KEY = QWEN_API_KEY  # Backward compatibility for imports

# Qwen VL model via DashScope API
MODEL_NAME = "qwen-vl-max"  # Qwen Vision Language model

API_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

# ============= DPI SCALING DETECTION =============

def get_dpi_scale_factor():
    """
    Get Windows DPI scaling factor.
    Returns the scale factor (e.g., 1.0 for 100%, 1.25 for 125%, 1.5 for 150%, 2.0 for 200%).
    """
    try:
        if sys.platform == 'win32':
            # Get DPI awareness
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except:
                pass
            
            # Get DPI for the primary monitor
            hdc = ctypes.windll.user32.GetDC(0)
            dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
            ctypes.windll.user32.ReleaseDC(0, hdc)
            
            # Standard DPI is 96, so scale factor is dpi/96
            scale_factor = dpi / 96.0
            logging.info(f"[VISION] DPI detected: {dpi} ({scale_factor:.2f}x scaling)")
            return scale_factor
        else:
            # Non-Windows: assume 1.0 (no scaling)
            return 1.0
    except Exception as e:
        logging.warning(f"[VISION] Could not detect DPI scaling: {e}, assuming 1.0x")
        return 1.0

def get_screen_info():
    """
    Get comprehensive screen information including DPI scaling.
    Returns dict with width, height, scale_factor, and effective dimensions.
    """
    try:
        screen_width, screen_height = pyautogui.size()
        scale_factor = get_dpi_scale_factor()
        
        # Effective dimensions (what the OS reports)
        effective_width = int(screen_width * scale_factor)
        effective_height = int(screen_height * scale_factor)
        
        info = {
            "width": screen_width,
            "height": screen_height,
            "scale_factor": scale_factor,
            "effective_width": effective_width,
            "effective_height": effective_height
        }
        
        logging.info(f"[VISION] Screen info: {screen_width}x{screen_height} @ {scale_factor:.2f}x scale")
        return info
    except Exception as e:
        logging.error(f"[VISION] Error getting screen info: {e}")
        return {
            "width": 1920,
            "height": 1080,
            "scale_factor": 1.0,
            "effective_width": 1920,
            "effective_height": 1080
        }

# ============= CONTEXT AWARENESS =============

# Store recent click history for context
_click_history = deque(maxlen=10)  # Last 10 clicks
_screen_state_cache = {}  # Cache screen state

def add_click_to_history(element_text: str, x: int, y: int, success: bool):
    """Record a click attempt in history"""
    _click_history.append({
        "text": element_text,
        "x": x,
        "y": y,
        "success": success,
        "timestamp": time.time()
    })

def get_recent_clicks():
    """Get recent click history"""
    return list(_click_history)

# ============= OCR NOISE FILTERING =============

def is_valid_element(text: str, min_length: int = 2) -> bool:
    """
    Filter out OCR noise and invalid elements.
    - Single characters are likely noise
    - Very short text might be icons/symbols
    - Empty or whitespace-only text
    """
    if not text or not text.strip():
        return False
    
    # Remove whitespace for length check
    clean_text = text.strip()
    
    # Filter single characters (likely OCR noise)
    if len(clean_text) < min_length:
        return False
    
    # Filter common OCR noise patterns
    noise_patterns = [
        "|", "!", ":", ";", ".", ",", "-", "_", "=", "+",
        "(", ")", "[", "]", "{", "}", "<", ">", "/", "\\"
    ]
    if clean_text in noise_patterns:
        return False
    
    # Filter if it's just punctuation
    if all(c in ".,;:!?-_=+()[]{}<>/\\|" for c in clean_text):
        return False
    
    return True

def filter_noise_elements(elements: list) -> list:
    """Filter out OCR noise from element list"""
    filtered = []
    for elem in elements:
        if not isinstance(elem, dict):
            continue
        
        text = elem.get("text", "").strip()
        if is_valid_element(text):
            filtered.append(elem)
        else:
            logging.debug(f"[VISION CLICK] Filtered noise element: '{text}'")
    
    logging.info(f"[VISION CLICK] Filtered {len(elements)} -> {len(filtered)} elements (removed {len(elements) - len(filtered)} noise)")
    return filtered

def capture_screen():
    """Capture screenshot and save to file"""
    try:
        logging.info(f"[VISION] Capturing screenshot...")
        screenshot = pyautogui.screenshot()
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(SCREENSHOT_PATH), exist_ok=True)
        
        screenshot.save(SCREENSHOT_PATH)
        file_size = os.path.getsize(SCREENSHOT_PATH)
        logging.info(f"[VISION] Screenshot saved: {SCREENSHOT_PATH} ({file_size} bytes)")
        return SCREENSHOT_PATH
    except Exception as e:
        logging.error(f"[VISION ERROR] Capture failed: {e}")
        import traceback
        logging.error(traceback.format_exc())
        return None

def encode_image(image_path):
    """Encode image to base64"""
    try:
        with open(image_path, "rb") as f:
            image_data = f.read()
            encoded = base64.b64encode(image_data).decode('utf-8')
            logging.info(f"[VISION] Image encoded: {len(encoded)} characters")
            return encoded
    except Exception as e:
        logging.error(f"[VISION ERROR] Image encoding failed: {e}")
        return None

def analyze_screen(task="Analyze the screen and suggest safe UI actions if any issues are visible."):
    """
    Analyze screen using Gemini Vision API and return actions.
    Returns list of actions, or raises VisionAPIError if API key is invalid.
    """
    logging.info(f"[VISION] Starting screen analysis with task: {task}")
    
    # SAFE KEY CHECK
    if not QWEN_API_KEY or QWEN_API_KEY.strip() == "" or "YOUR_" in QWEN_API_KEY or "HERE" in QWEN_API_KEY:
        error_msg = "Vision model not working properly. Please provide a valid QWEN_API_KEY in your .env file."
        logging.error(f"[VISION] {error_msg}")
        raise ValueError(error_msg)

    # Capture screenshot
    image_path = capture_screen()
    if not image_path or not os.path.exists(image_path):
        error_msg = "[VISION] Failed to capture screenshot"
        logging.error(error_msg)
        return []

    # Encode image
    base64_image = encode_image(image_path)
    if not base64_image:
        error_msg = "[VISION] Failed to encode image"
        logging.error(error_msg)
        return []

    # Build prompt
    prompt = (
        f"{task}\n\n"
        "IMPORTANT RULES:\n"
        "- NEVER open applications\n"
        "- NEVER type application names (notepad, chrome, vscode)\n"
        "- ONLY interact with already open and focused windows\n"
        "- If the target app is not open, return []\n"
        "- If no actions are needed, return []\n\n"
        "OUTPUT RULES:\n"
        "- Output ONLY valid JSON array\n"
        "- No explanations\n"
        "- No markdown\n"
        "- No code blocks\n\n"
        "Allowed actions (JSON format):\n"
        '[{"action":"MOVE","x":500,"y":300}]\n'
        '[{"action":"CLICK","x":100,"y":200}]\n'
        '[{"action":"DOUBLE_CLICK"}]\n'
        '[{"action":"RIGHT_CLICK"}]\n'
        '[{"action":"TYPE","text":"hello"}]\n'
        '[{"action":"KEY","key":"enter"}]\n'
        '[{"action":"WAIT","milliseconds":1000}]\n'
    )

    # Qwen API payload format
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

    try:
        logging.info(f"[VISION] Sending request to Qwen API...")
        logging.info(f"[VISION] API URL: {API_URL}")
        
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
        
        logging.info(f"[VISION] Response status: {response.status_code}")
        
        if response.status_code != 200:
            # Parse error response for better user feedback
            try:
                error_data = response.json()
                error_code = error_data.get("code", response.status_code)
                error_message = error_data.get("message", response.text)
                
                # Check for specific error types
                if error_code == 400 and ("api key" in str(error_message).lower() or "api_key" in str(error_data).lower()):
                    user_friendly_msg = "Vision model not working properly. Please provide a valid QWEN_API_KEY in your .env file."
                    logging.error(f"[VISION ERROR] {user_friendly_msg} (API returned {response.status_code})")
                    raise ValueError(user_friendly_msg)
                elif error_code == 401 or error_code == 403:
                    user_friendly_msg = "Vision model authentication failed. Please check your QWEN_API_KEY in .env file."
                    logging.error(f"[VISION ERROR] {user_friendly_msg} (API returned {response.status_code})")
                    raise ValueError(user_friendly_msg)
                else:
                    user_friendly_msg = f"Vision model error: {error_message}"
                    logging.error(f"[VISION ERROR] API returned {response.status_code}: {response.text}")
                    raise ValueError(user_friendly_msg)
            except ValueError:
                # Re-raise ValueError (API key errors)
                raise
            except:
                # Fallback if JSON parsing fails
                user_friendly_msg = f"Vision model not working properly. API returned error {response.status_code}."
                logging.error(f"[VISION ERROR] API returned {response.status_code}: {response.text}")
                raise ValueError(user_friendly_msg)

        data = response.json()
        logging.info(f"[VISION] Response structure: {list(data.keys())}")
        
        # Qwen API response structure
        if "output" not in data:
            error_msg = "[VISION ERROR] No output in response"
            logging.error(error_msg)
            logging.error(f"Response: {json.dumps(data, indent=2)}")
            return []
        
        output = data["output"]
        if "choices" not in output or len(output["choices"]) == 0:
            error_msg = "[VISION ERROR] No choices in response"
            logging.error(error_msg)
            logging.error(f"Response: {json.dumps(data, indent=2)}")
            return []
        
        choice = output["choices"][0]
        if "message" not in choice or "content" not in choice["message"]:
            error_msg = "[VISION ERROR] Invalid response structure"
            logging.error(error_msg)
            logging.error(f"Response: {json.dumps(data, indent=2)}")
            return []
        
        # Qwen returns content as a list or string
        content_obj = choice["message"]["content"]
        if isinstance(content_obj, list):
            # Extract text from content list
            content = ""
            for item in content_obj:
                if isinstance(item, dict) and "text" in item:
                    content += item["text"]
                elif isinstance(item, str):
                    content += item
        else:
            content = str(content_obj)
        logging.info(f"[VISION] Raw response length: {len(content)} characters")
        logging.info(f"[VISION RAW RESPONSE]: {content[:500]}...")  # First 500 chars

        if not content or content.strip() == "":
            logging.warning("[VISION] Empty response from API")
            return []

        # Robust JSON extraction
        original_content = content
        if "```" in content:
            # Remove markdown code blocks
            parts = content.split("```")
            for part in parts:
                if "[" in part and "]" in part:
                    content = part.strip()
                    if content.startswith("json"):
                        content = content[4:].strip()
                    break

        # Find JSON array
        start = content.find("[")
        end = content.rfind("]") + 1
        
        if start == -1 or end == 0:
            logging.warning("[VISION] No JSON array found in response")
            logging.debug(f"Content: {content}")
            return []

        json_str = content[start:end]
        logging.info(f"[VISION] Extracted JSON: {json_str[:200]}...")

        try:
            actions = json.loads(json_str)
            if not isinstance(actions, list):
                logging.warning(f"[VISION] Response is not a list: {type(actions)}")
                return []
            
            logging.info(f"[VISION] Successfully parsed {len(actions)} actions")
            return actions
        except json.JSONDecodeError as e:
            logging.error(f"[VISION ERROR] JSON decode failed: {e}")
            logging.error(f"JSON string: {json_str}")
            return []

    except requests.exceptions.Timeout:
        error_msg = "[VISION ERROR] Request timeout"
        logging.error(error_msg)
        return []
    except requests.exceptions.RequestException as e:
        error_msg = f"[VISION ERROR] Request failed: {e}"
        logging.error(error_msg)
        return []
    except KeyError as e:
        error_msg = f"[VISION ERROR] Missing key in response: {e}"
        logging.error(error_msg)
        logging.error(f"Response data: {json.dumps(data, indent=2) if 'data' in locals() else 'N/A'}")
        return []
    except Exception as e:
        error_msg = f"[VISION ERROR] Unexpected error: {e}"
        logging.error(error_msg)
        import traceback
        logging.error(traceback.format_exc())
        return []

def get_all_text_elements():
    """
    Get ALL visible clickable text elements on screen.
    Returns a list of all elements with text and coordinates.
    This is more reliable than asking for specific matches.
    """
    try:
        screen_width, screen_height = pyautogui.size()
        screen_info = f"Screen size: {screen_width}x{screen_height} pixels."
    except:
        screen_info = ""
    
    screen_info_dict = get_screen_info()
    screen_info = (
        f"Screen dimensions: {screen_info_dict['width']}x{screen_info_dict['height']} pixels.\n"
        f"DPI scaling: {screen_info_dict['scale_factor']:.2f}x\n"
        f"Coordinates start at (0,0) in the top-left corner.\n"
        f"IMPORTANT: All coordinates must be in actual pixel coordinates (not scaled)."
    )
    
    task = (
        "You are a screen reader. List ALL visible clickable text elements on the screen.\n\n"
        f"{screen_info}\n\n"
        "CRITICAL INSTRUCTIONS:\n"
        "- Scan the ENTIRE screen systematically from top to bottom, left to right\n"
        "- Find EVERY clickable text element (buttons, links, menu items, chat entries, list items, tabs, etc.)\n"
        "- For EACH element:\n"
        "  1. Read the EXACT text as it appears (preserve case, spacing, punctuation)\n"
        "  2. Identify the BOUNDING BOX of the clickable area (left, top, width, height)\n"
        "  3. Calculate the CENTER X,Y coordinates: x = left + width/2, y = top + height/2\n"
        "  4. Provide BOTH bounding box AND center coordinates for accuracy\n"
        "  5. For chat entries in a list, the bounding box should cover the ENTIRE clickable row\n"
        "  6. Be PRECISE - coordinates must match actual pixel positions on screen\n"
        "- DO NOT include single characters or punctuation-only elements (filter OCR noise)\n"
        "- DO NOT filter or skip valid elements - include ALL meaningful text elements\n"
        "- Elements in lists/chat should be included individually\n"
        "- If text is truncated (e.g., '...'), include what's visible\n"
        "- Read text carefully - OCR accuracy is critical\n"
        "- Coordinate accuracy is CRITICAL - double-check your calculations\n\n"
        "OUTPUT FORMAT - CRITICAL:\n"
        "- You MUST output ONLY a valid JSON array\n"
        "- Start with [ and end with ]\n"
        "- Each element: {{\"text\": \"exact text as shown\", \"x\": <center_x>, \"y\": <center_y>, \"left\": <left>, \"top\": <top>, \"width\": <width>, \"height\": <height>}}\n"
        "- Example: [{{\"text\": \"CSE ALL YEARS\", \"x\": 200, \"y\": 500, \"left\": 150, \"top\": 480, \"width\": 100, \"height\": 40}}, {{\"text\": \"Yasvanth Annaya Cse\", \"x\": 200, \"y\": 450, \"left\": 150, \"top\": 430, \"width\": 100, \"height\": 40}}]\n"
        "- Return [] only if screen is completely blank\n"
        "- NO explanations\n"
        "- NO markdown\n"
        "- NO code blocks\n"
        "- NO text before or after the JSON array\n"
        "- Maximum 100 elements (prioritize visible/important ones)\n"
        "- The response must be parseable as JSON - validate it before sending\n"
        "- VERIFY: Each coordinate must accurately point to the center of its corresponding text element\n"
        "- VERIFY: Bounding box coordinates must be valid (left < x < left+width, top < y < top+height)\n"
    )
    
    # Use the same API call structure as analyze_screen
    if not QWEN_API_KEY or QWEN_API_KEY.strip() == "" or "YOUR_" in QWEN_API_KEY or "HERE" in QWEN_API_KEY:
        error_msg = "Vision model not working properly. Please provide a valid QWEN_API_KEY in your .env file."
        logging.error(f"[VISION] {error_msg}")
        return []
    
    # Capture screenshot
    image_path = capture_screen()
    if not image_path or not os.path.exists(image_path):
        return []
    
    # Encode image
    base64_image = encode_image(image_path)
    if not base64_image:
        return []
    
    # Qwen API payload format
    payload = {
        "model": MODEL_NAME,
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"text": task},
                        {"image": f"data:image/png;base64,{base64_image}"}
                    ]
                }
            ]
        },
        "parameters": {
            "temperature": 0.0,
            "max_tokens": 8192  # Increased for large lists of elements
        }
    }
    
    try:
        # Reduced timeout for form detection (OCR fallback should be fast)
        # Use shorter timeout to avoid blocking form filling
        headers = {
            "Authorization": f"Bearer {QWEN_API_KEY}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            API_URL,
            json=payload,
            headers=headers,
            timeout=20  # Reduced from 40 to 20 seconds
        )
        
        if response.status_code != 200:
            logging.error(f"[VISION] Failed to get text elements: {response.status_code}")
            return []
        
        data = response.json()
        if "output" not in data or "choices" not in data["output"] or len(data["output"]["choices"]) == 0:
            return []
        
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
            logging.warning(f"[VISION CLICK] Empty response from API")
            return []
        
        # Log raw response for debugging
        logging.info(f"[VISION CLICK] Raw API response length: {len(content)} chars")
        logging.debug(f"[VISION CLICK] Raw API response (first 500 chars): {content[:500]}")
        
        # Extract JSON array - try multiple methods
        start = content.find("[")
        
        if start == -1:
            logging.warning(f"[VISION CLICK] No '[' found in response")
            logging.warning(f"[VISION CLICK] Full response: {content}")
            return []
        
        # Find the matching closing bracket
        # Count brackets to find the proper closing bracket
        bracket_count = 0
        end = start
        for i in range(start, len(content)):
            if content[i] == '[':
                bracket_count += 1
            elif content[i] == ']':
                bracket_count -= 1
                if bracket_count == 0:
                    end = i + 1
                    break
        
        # If we didn't find a closing bracket, try rfind as fallback
        if bracket_count != 0:
            end = content.rfind("]") + 1
            if end == 0:
                logging.warning(f"[VISION CLICK] No matching ']' found, response may be truncated")
                logging.warning(f"[VISION CLICK] Response length: {len(content)}, last 200 chars: {content[-200:]}")
                # Try to fix truncated JSON
                json_str = content[start:]
                
                # Remove any trailing incomplete JSON
                # Find the last complete JSON object
                last_complete_obj = json_str.rfind('}')
                if last_complete_obj != -1:
                    json_str = json_str[:last_complete_obj + 1]
                    # Add closing bracket for the array
                    json_str = json_str + "]"
                    logging.info(f"[VISION CLICK] Attempting to fix truncated JSON by closing last complete object")
                else:
                    # No complete objects found - try to close what we have
                    # Remove trailing incomplete content
                    json_str = json_str.rstrip()
                    # Remove trailing comma if present
                    if json_str.endswith(','):
                        json_str = json_str[:-1]
                    # Try to find last complete number or string value
                    # Simple heuristic: find last }, add ]
                    if '}' in json_str:
                        last_brace = json_str.rfind('}')
                        json_str = json_str[:last_brace + 1] + "]"
                        logging.info(f"[VISION CLICK] Attempting to fix truncated JSON by closing with last brace")
                    else:
                        logging.error(f"[VISION CLICK] Could not fix truncated JSON - no complete objects found")
                        return []
            else:
                json_str = content[start:end]
        else:
            json_str = content[start:end]
        
        # Try to parse the JSON
        try:
            elements = json.loads(json_str)
            
            if not isinstance(elements, list):
                logging.error(f"[VISION CLICK] Response is not a list: {type(elements)}")
                return []
            
            logging.info(f"[VISION CLICK] Successfully parsed {len(elements)} text elements from vision model")
            return elements
        except json.JSONDecodeError as e:
            logging.error(f"[VISION CLICK] JSON decode error: {e}")
            logging.error(f"[VISION CLICK] JSON string (first 500 chars): {json_str[:500]}")
            logging.error(f"[VISION CLICK] JSON string (last 200 chars): {json_str[-200:]}")
            # Try to fix common JSON issues
            try:
                # Remove trailing comma before closing bracket
                json_str_fixed = json_str.rstrip().rstrip(',') + ']'
                elements = json.loads(json_str_fixed)
                if isinstance(elements, list):
                    logging.info(f"[VISION CLICK] Fixed JSON and parsed {len(elements)} elements")
                    return elements
            except:
                pass
            return []
        
    except Exception as e:
        logging.error(f"[VISION CLICK] Error getting text elements: {e}")
        import traceback
        logging.error(traceback.format_exc())
        return []

def click_element(target_description: str):
    """
    Smart click function using tiered strategy: DOM → UIA → Vision → Verify → Retry
    This is the main entry point for clicking elements.
    Falls back to legacy vision-only click if smart_click is not available.
    """
    try:
        # Try smart click first (tiered system)
        from smart_click import smart_click
        logging.info(f"[CLICK] Using smart click engine for: {target_description}")
        return smart_click(target_description, max_retries=3)
    except ImportError:
        logging.warning("[CLICK] smart_click not available, using legacy vision-only click")
        # Fall through to legacy implementation
    except Exception as e:
        logging.error(f"[CLICK] Smart click error: {e}, falling back to legacy")
        # Fall through to legacy implementation
    
    # LEGACY VISION-ONLY CLICK (preserved for compatibility)
    logging.info(f"[VISION CLICK] Looking for: {target_description}")
    
    # Normalize target description for matching
    target_normalized = target_description.lower().strip()
    target_words = target_normalized.split()
    
    # Get screen dimensions for context
    try:
        screen_width, screen_height = pyautogui.size()
        screen_info = f"Screen size: {screen_width}x{screen_height} pixels. Coordinates start at (0,0) top-left corner."
    except:
        screen_info = "Coordinates start at (0,0) top-left corner."
    
    try:
        # STEP 1: Get ALL text elements (not just matching ones)
        # This is more reliable - we get everything, then filter programmatically
        all_elements = get_all_text_elements()
        
        if not all_elements or len(all_elements) == 0:
            logging.warning(f"[VISION CLICK] No text elements found on screen")
            return False
        
        logging.info(f"[VISION CLICK] Found {len(all_elements)} total text elements on screen")
        
        # Log ALL elements for debugging (not just first 10)
        logging.info(f"[VISION CLICK] All elements found:")
        for i, elem in enumerate(all_elements):
            if isinstance(elem, dict):
                text = elem.get('text', '')
                x = elem.get('x')
                y = elem.get('y')
                # Highlight if it matches our target
                match_indicator = " ⭐" if text.lower() == target_normalized else ""
                logging.info(f"[VISION CLICK]   {i+1}. '{text}' at ({x}, {y}){match_indicator}")
        
        # STEP 2: Advanced programmatic matching with multiple strategies
        best_match = None
        best_score = -1
        
        for candidate in all_elements:
            if not isinstance(candidate, dict):
                continue
            
            # Extract text and coordinates
            original_text = candidate.get("text", "").strip()
            candidate_text = original_text.lower().strip()
            x = candidate.get("x")
            y = candidate.get("y")
            
            if not candidate_text or x is None or y is None:
                continue
            
            # Calculate match score using multiple strategies
            score = 0
            
            # Strategy 1: Exact case-insensitive match (HIGHEST PRIORITY)
            if candidate_text == target_normalized:
                score = 10000
                logging.info(f"[VISION CLICK] ✅ EXACT MATCH: '{original_text}' (score: {score})")
            
            # Strategy 2: Exact phrase contained (case-insensitive)
            elif target_normalized in candidate_text:
                # Check if it's at word boundaries (not just substring)
                import re
                pattern = r'\b' + re.escape(target_normalized) + r'\b'
                if re.search(pattern, candidate_text):
                    score = 5000
                    logging.info(f"[VISION CLICK] ✅ PHRASE MATCH: '{original_text}' (score: {score})")
                else:
                    score = 2000
                    logging.info(f"[VISION CLICK] ⚠️ SUBSTRING MATCH: '{original_text}' (score: {score})")
            
            # Strategy 3: All words present in correct order (but not exact match)
            elif all(word in candidate_text for word in target_words):
                matched_words = sum(1 for word in target_words if word in candidate_text)
                score = 1000 + matched_words * 100
                # Bonus if words appear in order
                words_in_order = True
                last_pos = -1
                for word in target_words:
                    pos = candidate_text.find(word, last_pos + 1)
                    if pos == -1:
                        words_in_order = False
                        break
                    last_pos = pos
                if words_in_order:
                    score += 500
                # CRITICAL: Penalty if candidate has EXTRA words (e.g., "yasvanth annaya cse" vs "cse all years")
                # Count words in candidate that are NOT in target
                candidate_words = candidate_text.split()
                extra_words = [w for w in candidate_words if w not in target_words]
                if extra_words:
                    # Heavy penalty for extra words - this prevents "yasvanth annaya cse" from matching "cse all years"
                    score -= len(extra_words) * 200
                    if score < 0:
                        score = 0
                logging.info(f"[VISION CLICK] ⚠️ ALL WORDS MATCH: '{original_text}' (score: {score}, extra_words: {len(extra_words) if extra_words else 0})")
            
            # Strategy 4: Most words match (lower priority) - but heavily penalized
            else:
                matched_words = sum(1 for word in target_words if word in candidate_text)
                if matched_words > 0:
                    # Only give score if MOST words match (at least 70%)
                    if matched_words >= len(target_words) * 0.7:
                        score = matched_words * 5
                        # Heavy penalty for missing words
                        missing_words = len(target_words) - matched_words
                        score -= missing_words * 100
                        if score < 0:
                            score = 0
                        logging.debug(f"[VISION CLICK] ⚠️ PARTIAL MATCH: '{original_text}' (score: {score}, matched: {matched_words}/{len(target_words)})")
                    else:
                        # Too few words match - reject
                        score = 0
            
            # Update best match if this is better
            if score > best_score:
                best_score = score
                best_match = {
                    "text": candidate_text, 
                    "x": x, 
                    "y": y, 
                    "original_text": original_text,
                    "score": score
                }
        
        # Check if we have a good enough match
        # Require at least 1000 points (exact match or all words match with minimal penalty)
        if best_match is None or best_score < 1000:
            logging.warning(f"[VISION CLICK] ❌ No good match found for '{target_description}'. Best score: {best_score}")
            if best_match:
                logging.warning(f"[VISION CLICK] Best candidate was: '{best_match['original_text']}' (score: {best_score})")
            return False
        
        # Log the selected match
        logging.info(f"[VISION CLICK] Selected match: '{best_match['original_text']}' at ({best_match['x']}, {best_match['y']}) with score {best_score}")
        
        # Execute click on the best match
        try:
            screen_width, screen_height = pyautogui.size()
            x = int(best_match['x'])
            y = int(best_match['y'])
            # Clamp coordinates to screen bounds
            x = max(0, min(screen_width - 1, x))
            y = max(0, min(screen_height - 1, y))
            logging.info(f"[VISION CLICK] Clicking at coordinates: ({x}, {y}) [Screen: {screen_width}x{screen_height}]")
            pyautogui.click(x, y)
            time.sleep(0.3)
            logging.info(f"[VISION CLICK] Successfully clicked: {best_match['original_text']}")
            return True
        except Exception as e:
            logging.error(f"[VISION CLICK ERROR] Failed to click: {e}")
            return False
            
    except ValueError as e:
        # Re-raise API key errors
        raise
    except Exception as e:
        logging.error(f"[VISION CLICK ERROR] {e}")
        import traceback
        logging.error(traceback.format_exc())
        return False

def execute_actions(actions):
    """Execute a list of UI actions"""
    if not actions:
        logging.info("[VISION] No actions to perform.")
        return

    if not isinstance(actions, list):
        logging.error(f"[VISION ERROR] Actions must be a list, got {type(actions)}")
        return

    logging.info(f"[VISION] Executing {len(actions)} actions...")
    pyautogui.FAILSAFE = True

    executed_count = 0
    for i, act in enumerate(actions):
        try:
            if not isinstance(act, dict):
                logging.warning(f"[ACTION {i+1}] Skipping non-dict action: {act}")
                continue

            # -------- NORMALIZE GEMINI OUTPUT --------
            action = None
            action_data = act

            # Case 1: {"action":"TYPE"}
            if "action" in act:
                action = act["action"].upper()
                action_data = act

            # Case 2: {"type":"TYPE"}
            elif "type" in act:
                action = act["type"].upper()
                action_data = act

            # Case 3: {"CLICK": {...}}
            elif len(act) == 1:
                action = list(act.keys())[0].upper()
                action_data = act[action] if isinstance(act[action], dict) else act

            # Case 4: {"text":"hello"} → assume TYPE
            elif "text" in act:
                action = "TYPE"
                action_data = act

            # Case 5: {"key":"enter"} → assume KEY
            elif "key" in act:
                action = "KEY"
                action_data = act

            else:
                logging.warning(f"[ACTION {i+1}] Unknown format: {act}")
                continue

            if not action:
                logging.warning(f"[ACTION {i+1}] Could not determine action type: {act}")
                continue

            logging.info(f"[ACTION {i+1}] Executing: {action}")

            # -------- EXECUTION --------
            if action == "MOVE":
                x = action_data.get("x")
                y = action_data.get("y")
                if x is not None and y is not None:
                    pyautogui.moveTo(x, y, duration=0.4)
                else:
                    logging.warning(f"[ACTION {i+1}] MOVE missing x or y coordinates")

            elif action == "CLICK":
                x = action_data.get("x")
                y = action_data.get("y")
                if x is not None and y is not None:
                    # Validate and clamp coordinates to screen bounds
                    try:
                        screen_width, screen_height = pyautogui.size()
                        x = int(x)
                        y = int(y)
                        # Clamp coordinates to screen bounds
                        x = max(0, min(screen_width - 1, x))
                        y = max(0, min(screen_height - 1, y))
                        logging.info(f"[ACTION {i+1}] Clicking at coordinates: ({x}, {y}) [Screen: {screen_width}x{screen_height}]")
                        pyautogui.click(x, y)
                    except Exception as e:
                        logging.warning(f"[ACTION {i+1}] Coordinate validation failed: {e}, using original coordinates")
                        pyautogui.click(int(x), int(y))
                else:
                    logging.warning(f"[ACTION {i+1}] CLICK missing coordinates, clicking at current position")
                    pyautogui.click()  # Click at current position
                time.sleep(0.3)  # Slightly longer delay for click reliability

            elif action == "DOUBLE_CLICK":
                pyautogui.doubleClick()
                time.sleep(0.2)

            elif action == "RIGHT_CLICK":
                pyautogui.rightClick()
                time.sleep(0.2)

            elif action == "TYPE":
                text = action_data.get("text", "")
                if text:
                    pyautogui.write(text, interval=0.05)
                    time.sleep(0.2)
                else:
                    logging.warning(f"[ACTION {i+1}] TYPE action missing text")

            elif action == "KEY":
                key = action_data.get("key", "").lower().strip()
                if key:
                    if "+" in key:
                        keys = [k.strip() for k in key.split("+")]
                        pyautogui.hotkey(*keys)
                    else:
                        pyautogui.press(key)
                    time.sleep(0.2)
                else:
                    logging.warning(f"[ACTION {i+1}] KEY action missing key")

            elif action == "WAIT":
                milliseconds = action_data.get("milliseconds", 500)
                time.sleep(milliseconds / 1000.0)

            else:
                logging.warning(f"[ACTION {i+1}] Unknown action type: {action}")
                continue

            executed_count += 1
            logging.info(f"[ACTION {i+1}] Successfully executed: {action}")

        except Exception as e:
            logging.error(f"[ACTION {i+1}] Error executing action: {e}")
            logging.error(f"Action data: {act}")
            import traceback
            logging.error(traceback.format_exc())
            continue

    logging.info(f"[VISION] Completed: {executed_count}/{len(actions)} actions executed successfully")





# import pyautogui
# import time
# import os
# import base64
# import json
# from openai import OpenAI

# # ===================== CONFIG =====================

# SCREENSHOT_PATH = os.path.join(
#     os.path.expanduser("~"),
#     "OneDrive",
#     "Desktop",
#     "friday_screenshot.png"
# )

# # 🔐 OpenRouter API Key (DO NOT hardcode in real projects)
# OPENROUTER_API_KEY = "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"

# # ✅ Qwen 2.5 VL (FREE tier)
# MODEL = "qwen/qwen2.5-vl-32b-instruct:free"

# client = OpenAI(
#     api_key=OPENROUTER_API_KEY,
#     base_url="https://openrouter.ai/api/v1"
# )

# # ===================== UTILITIES =====================

# def capture_screen():
#     try:
#         screenshot = pyautogui.screenshot()
#         screenshot.save(SCREENSHOT_PATH)
#         print(f"[VISION] Screenshot saved → {SCREENSHOT_PATH}")
#         return SCREENSHOT_PATH
#     except Exception as e:
#         print(f"[VISION ERROR] Screenshot failed: {e}")
#         return None


# def encode_image(image_path):
#     with open(image_path, "rb") as f:
#         return base64.b64encode(f.read()).decode("utf-8")


# # ===================== VISION =====================

# def analyze_screen(
#     task="Analyze the screen and suggest safe UI actions if any issues are visible."
# ):
#     if not OPENROUTER_API_KEY.startswith("sk-or-"):
#         print("[VISION] Invalid OpenRouter API key!")
#         return []

#     image_path = capture_screen()
#     if not image_path or not os.path.exists(image_path):
#         return []

#     base64_image = encode_image(image_path)

#     # 🔒 Strict anti-hallucination prompt
#     prompt = f"""
# {task}

# You are a Windows desktop vision automation agent.

# RULES:
# - Read ONLY what is visible.
# - Do NOT guess or hallucinate.
# - If unsure, return [].
# - Output ONLY valid JSON array.
# - No explanations, no markdown.

# Allowed actions schema:
# [
#   {{"action":"MOVE","x":500,"y":300}},
#   {{"action":"CLICK"}},
#   {{"action":"DOUBLE_CLICK"}},
#   {{"action":"RIGHT_CLICK"}},
#   {{"action":"TYPE","text":"hello"}},
#   {{"action":"KEY","key":"ctrl+c"}},
#   {{"action":"WAIT","milliseconds":1000}}
# ]

# Coordinates:
# - (0,0) is top-left of screen.
# """

#     try:
#         response = client.chat.completions.create(
#             model=MODEL,
#             messages=[
#                 {
#                     "role": "user",
#                     "content": [
#                         {"type": "text", "text": prompt},
#                         {
#                             "type": "image_url",
#                             "image_url": {
#                                 "url": f"data:image/png;base64,{base64_image}"
#                             }
#                         }
#                     ]
#                 }
#             ],
#             max_tokens=500,
#             temperature=0.0
#         )

#         content = response.choices[0].message.content.strip()
#         print(f"[VISION RAW RESPONSE]\n{content}")

#         # Extract JSON safely
#         start = content.find("[")
#         end = content.rfind("]") + 1
#         if start == -1 or end <= 0:
#             return []

#         actions = json.loads(content[start:end])
#         return actions if isinstance(actions, list) else []

#     except Exception as e:
#         print(f"[VISION ERROR] {e}")
#         return []


# # ===================== ACTION EXECUTOR =====================

# def execute_actions(actions):
#     if not actions:
#         print("[VISION] No actions to perform.")
#         return

#     print(f"[VISION] Executing {len(actions)} actions...")
#     pyautogui.FAILSAFE = True

#     for act in actions:
#         try:
#             action = act["action"].upper()

#             if action == "MOVE":
#                 pyautogui.moveTo(act["x"], act["y"], duration=0.4)

#             elif action == "CLICK":
#                 pyautogui.click()

#             elif action == "DOUBLE_CLICK":
#                 pyautogui.doubleClick()

#             elif action == "RIGHT_CLICK":
#                 pyautogui.rightClick()

#             elif action == "TYPE":
#                 pyautogui.write(act["text"], interval=0.05)

#             elif action == "KEY":
#                 key = act["key"].lower()
#                 if "+" in key:
#                     pyautogui.hotkey(*[k.strip() for k in key.split("+")])
#                 else:
#                     pyautogui.press(key)

#             elif action == "WAIT":
#                 time.sleep(act["milliseconds"] / 1000)

#         except Exception as e:
#             print(f"[ACTION ERROR] {e}")
#             break