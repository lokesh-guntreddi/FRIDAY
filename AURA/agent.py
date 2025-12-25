import logging
import time
import re
import pyautogui
from typing import Dict

from intent_extractor import extract_intent
from session import SESSION
from ai_chat import ask_general
from shortcuts import SHORTCUTS
from shortcut_executor import run_shortcut
from app_launcher import open_app_via_search
from window_manager import minimize_all, maximize_current, minimize_current, safe_focus_window, safe_maximize_if_needed, focus_app_window, verify_window_focused
from browser_actions import (
    chrome_search,
    search_youtube as search_youtube_legacy,
    play_first_video,
    pause_resume,
    volume_up,
    volume_down,
    mute_unmute,
)
from youtube_controls import (
    play_video,
    pause_video,
    resume_video,
    next_video,
    previous_video,
    replay_video,
    fast_forward,
    rewind,
    increase_volume,
    decrease_volume,
    set_volume_percent,
    max_volume,
    silent_mode,
    mute_video,
    fullscreen,
    exit_fullscreen,
    theater_mode,
    picture_in_picture,
    mini_player,
    increase_speed,
    decrease_speed,
    set_speed,
    reset_speed,
    search_youtube,
    open_comments,
    scroll_comments,
    scroll_to_top,
    like_video,
    dislike_video,
)
from file_ops import (
    create_folder,
    create_file,
    write_file,
    delete_path,
    open_folder,
    open_file,
    undo_last,
    redo_last,
)
from vision import analyze_screen, execute_actions, click_element
from gui import update_history
from write_handler import smart_write
from system_volume import (
    increase_volume as increase_system_volume,
    decrease_volume as decrease_system_volume,
    mute_unmute as toggle_system_mute,
    set_volume_percent as set_system_volume,
)
from form_intelligence import fill_form_intelligently
from speaker import speak

# Multi-agent system (Perplexity-style)
_commander = None

def get_commander():
    """Get or create CommanderAgent instance"""
    global _commander
    if _commander is None:
        try:
            from agents import CommanderAgent
            _commander = CommanderAgent()
            logging.info("[AGENT] Multi-agent system initialized")
        except Exception as e:
            logging.warning(f"[AGENT] Multi-agent system not available: {e}")
            _commander = None
    return _commander

def run_agent(command: str):
    """
    Main intent execution dispatcher.
    ALWAYS returns a string response (never None).
    NEVER raises.
    """
    # Extract intent first
    try:
        intent = extract_intent(command)
    except Exception as e:
        logging.error(f"Intent extraction failed: {e}")
        intent = {"type": "knowledge"}

    if not isinstance(intent, dict):
        intent = {"type": "knowledge"}

    # Try multi-agent system first, fall back to legacy
    commander = get_commander()
    if commander:
        try:
            response = commander.execute(command, intent)
            logging.info(f"[RESPONSE] Generated: {response}")
            print(f"[RESPONSE] Generated: {response}")
            update_history(f"You: {command}\nFriday: {response}")
            return response
        except Exception as e:
            logging.warning(f"[AGENT] CommanderAgent failed, falling back to legacy: {e}")
            import traceback
            logging.error(traceback.format_exc())
    
    # Fall back to legacy implementation
    return run_agent_legacy(command, intent)

def run_agent_legacy(command: str, intent: Dict = None):
    """
    Legacy implementation (backward compatible).
    Called by CommanderAgent or as fallback.
    """
    if intent is None:
        try:
            intent = extract_intent(command)
        except Exception as e:
            logging.error(f"Intent extraction failed: {e}")
            intent = {"type": "knowledge"}

    logging.info(f"[AGENT] Command: {command}")
    logging.info(f"[AGENT] Intent: {intent}")
    print(f"[AGENT] Command: {command}")
    print(f"[AGENT] Intent: {intent}")
    import json
    print(f"[AGENT] Intent (formatted): {json.dumps(intent, indent=2)}")

    itype = intent.get("type", "knowledge")
    command_lower = command.lower().strip()
    
    logging.info(f"[AGENT] Intent type: {itype}")
    print(f"[AGENT] Intent type: {itype}")
    
    # ---------- SYSTEM VOLUME vs YOUTUBE VOLUME DETECTION ----------
    # Check if command is a volume command without YouTube context
    volume_keywords = ["volume", "mute", "unmute", "sound"]
    is_volume_command = any(keyword in command_lower for keyword in volume_keywords)
    has_youtube_context = "youtube" in command_lower or SESSION.get("site") == "youtube"
    
    # If it's a volume command but was classified as YouTube and YouTube is NOT mentioned, fix it
    if is_volume_command and itype == "youtube" and not has_youtube_context:
        logging.info(f"[AGENT] Volume command without YouTube context, converting to 'system_volume': {command}")
        itype = "system_volume"
        intent["type"] = "system_volume"
        # Extract action from command
        if "increase" in command_lower or "up" in command_lower:
            intent["action"] = "volume_up"
        elif "decrease" in command_lower or "down" in command_lower:
            intent["action"] = "volume_down"
        elif "mute" in command_lower:
            intent["action"] = "mute"
        elif "set" in command_lower or "percent" in command_lower or "%" in command_lower:
            intent["action"] = "set_volume"
            # Extract percentage
            numbers = re.findall(r'\d+', command_lower)
            if numbers:
                intent["percent"] = int(numbers[0])
    
    # ---------- YOUTUBE CONTEXT PERSISTENCE (Check if YouTube is active) ----------
    is_youtube_active = SESSION.get("site") == "youtube" and SESSION.get("app") == "chrome"
    
    # YouTube command patterns (including singular/plural variations)
    youtube_command_patterns = {
        "open_comments": ["open comment", "open comments", "show comment", "show comments", "view comment", "view comments"],
        "scroll_comments": ["scroll comment", "scroll comments", "scroll down comment", "scroll down comments"],
        "scroll_to_top": ["scroll to top", "go to top", "top of page"],
        "like": ["like", "like video", "like this video", "like the video", "thumbs up"],
        "dislike": ["dislike", "dislike video", "dislike this video", "thumbs down"],
        "play": ["play", "play video", "play the video"],
        "pause": ["pause", "pause video"],
        "next": ["next", "next video", "skip video"],
        "previous": ["previous", "previous video", "last video"],
    }
    
    # If YouTube is active, check if command matches YouTube patterns
    # BUT skip if it's already been classified as system_volume
    if is_youtube_active and itype != "system_volume":
        # Check if command matches any YouTube pattern
        matched_action = None
        for action, patterns in youtube_command_patterns.items():
            if any(pattern in command_lower for pattern in patterns):
                matched_action = action
                break
        
        # Also check for general YouTube keywords
        youtube_keywords = [
            "play", "pause", "resume", "next", "previous", "replay", "rewind", "forward",
            "fullscreen", "theater", "picture", "mini", "speed", "comment", "like", "dislike", 
            "subscribe", "scroll"
        ]
        has_youtube_keyword = any(keyword in command_lower for keyword in youtube_keywords) or "youtube" in command_lower
        
        # Force YouTube intent if we're on YouTube and command looks YouTube-related
        if (matched_action or has_youtube_keyword) and itype not in ["youtube", "browser"]:
            logging.info(f"[AGENT] YouTube context detected, converting '{itype}' to 'youtube' (action: {matched_action})")
            itype = "youtube"
            intent["type"] = "youtube"
            # Set the action if we matched a pattern
            if matched_action:
                intent["action"] = matched_action
    
    # ---------- ENTER KEY SHORTCUT DETECTION (Check first - "enter" alone = press Enter key) ----------
    if command_lower == "enter" or command_lower == "press enter":
        # User wants to press Enter key, not type text
        if run_shortcut("enter", safe=True):
            response = "Pressed Enter key"
            update_history(f"You: {command}\nFriday: {response}")
            return response
        else:
            return "Failed to press Enter key"
    
    # ---------- WRITE COMMAND DETECTION (Check before knowledge to catch misclassifications) ----------
    if command_lower.startswith(("write", "type")):
        # Even if misclassified, treat as write command
        if itype != "write":
            logging.warning(f"[AGENT] Command starts with write/type but intent is '{itype}', forcing to 'write'")
            itype = "write"
            intent["type"] = "write"
    
    # If command starts with "enter" but has text after it, treat as typing
    if command_lower.startswith("enter ") and len(command_lower) > 6:
        # "enter X" = type X, treat as write command
        if itype != "write":
            logging.warning(f"[AGENT] Command 'enter X' detected, forcing to 'write'")
            itype = "write"
            intent["type"] = "write"

    # ---------- CHROME SEARCH DETECTION (When Chrome is already open) ----------
    # If Chrome is already open and user says "search X" (without "open chrome"), treat as browser search
    if SESSION.get("app") == "chrome" and itype == "knowledge":
        # Check if command looks like a search query (starts with "search" or is a simple query)
        if command_lower.startswith("search ") or (len(command_lower.split()) <= 5 and not any(qword in command_lower for qword in ["what is", "who is", "explain", "define", "how", "why", "when", "where"])):
            # Extract query: if starts with "search ", remove it; otherwise use whole command
            if command_lower.startswith("search "):
                query = command[len("search "):].strip()
            else:
                query = command.strip()
            
            if query:
                logging.info(f"[AGENT] Chrome is open, converting knowledge intent to browser search: '{query}'")
                print(f"[AGENT] Chrome is open, converting knowledge intent to browser search: '{query}'")
                itype = "browser"
                intent["type"] = "browser"
                intent["steps"] = [{"action": "search", "query": query}]
                # Fall through to browser handler below

    # ---------- KNOWLEDGE / GENERAL ----------
    if itype == "knowledge":
        try:
            logging.info("[ACTION] Calling LLM for knowledge query...")
            print("[ACTION] Calling LLM for knowledge query...")
            response = ask_general(command)
            logging.info(f"[RESPONSE] Generated: {response}")
            print(f"[RESPONSE] Generated: {response}")
            # Update GUI history
            update_history(f"You: {command}\nFriday: {response}")
            return response
        except Exception as e:
            logging.error(f"Knowledge error: {e}")
            error_msg = "I had trouble answering that."
            logging.info(f"[RESPONSE] Error response: {error_msg}")
            print(f"[RESPONSE] Error response: {error_msg}")
            update_history(f"You: {command}\nFriday: {error_msg}")
            return error_msg

    # ---------- APP LAUNCH ----------
    if itype == "app_launch":
        # Check if this should actually be a browser intent (if it has steps)
        steps = intent.get("steps", [])
        if steps:
            # This is actually a browser command (e.g., "open chrome and search X")
            logging.info(f"[AGENT] APP_LAUNCH has steps, converting to BROWSER intent: {steps}")
            print(f"[AGENT] APP_LAUNCH has steps, converting to BROWSER intent: {steps}")
            itype = "browser"
            intent["type"] = "browser"
            # Continue to browser handler below
        
        app = intent.get("app")
        if not app and itype == "app_launch":
            return "Which app should I open?"

        # If we converted to browser, skip app_launch handler and let it fall through to browser handler
        if itype == "browser":
            logging.info(f"[AGENT] Converted APP_LAUNCH to BROWSER, skipping app_launch handler")
            print(f"[AGENT] Converted APP_LAUNCH to BROWSER, skipping app_launch handler")
            # Skip all app_launch handler code - let it fall through to browser handler
            pass
        else:
            logging.info(f"[AGENT] APP LAUNCH: Command='{command}', App='{app}', Intent={intent}")

            # Check if app is already open to prevent duplicate launches
            current_app = SESSION.get("app")
            logging.info(f"[AGENT] Current app in session: {current_app}, Target app: {app}")
            
            if current_app == app:
                # App is already open, just focus it
                logging.info(f"[AGENT] App {app} is already open, focusing it")
                # Use safe focus method: Alt+Tab for non-browser apps, click address bar for browsers
                if app == "chrome" or "browser" in app.lower():
                    logging.info(f"[AGENT] Focusing browser app: {app}")
                    screen_width, screen_height = pyautogui.size()
                    pyautogui.click(screen_width // 2, 50)  # Address bar area (safe)
                else:
                    # For non-browser apps, use Alt+Tab to focus without clicking
                    # This avoids accidentally clicking close button on small windows like Notepad
                    logging.info(f"[AGENT] Focusing non-browser app: {app}")
                    pyautogui.hotkey("alt", "tab")
                time.sleep(0.3)
                response = f"{app} is already open"
                update_history(f"You: {command}\nFriday: {response}")
                return response

            # DO NOT use minimize_all() - it uses Win+D toggle which can close apps
            # Just open the app directly - it will come to front naturally
            logging.info(f"[AGENT] Opening app: {app}")
            logging.info(f"[AGENT] Calling open_app_via_search('{app}')")
            open_app_via_search(app)
            logging.info(f"[AGENT] Waiting 2.0 seconds for app to fully open")
            time.sleep(2.0)  # Wait for app to fully open
            
            # DON'T use maximize_current() - it might cause issues
            # For browser apps (Chrome), click in address bar area
            # For other apps (Notepad, etc.), don't click - just wait for focus
            # Clicking in the wrong area can close small windows like Notepad
            if app == "chrome" or "browser" in app.lower():
                # Browser apps: click in address bar area (safe)
                logging.info(f"[AGENT] Browser app detected, clicking in address bar area")
                screen_width, screen_height = pyautogui.size()
                pyautogui.click(screen_width // 2, 50)  # Address bar area
                time.sleep(0.5)
            else:
                # Non-browser apps: don't click, just wait for natural focus
                # The app will come to front automatically after opening
                logging.info(f"[AGENT] Non-browser app, waiting for natural focus")
                time.sleep(0.3)  # Just a small wait for focus
            
            # Maximize window if it's not already maximized
            # Some apps open maximized by default, some don't
            logging.info(f"[AGENT] Checking if window needs to be maximized")
            safe_maximize_if_needed()

            SESSION["app"] = app
            logging.info(f"[AGENT] Updated SESSION['app'] = '{app}'")
            
            # Clear YouTube context when switching apps (unless explicitly opening Chrome)
            if app != "chrome":
                SESSION["site"] = None
                logging.info(f"[AGENT] Cleared SESSION['site'] (switched from Chrome)")

            response = f"{app} opened"
            logging.info(f"[AGENT] APP LAUNCH COMPLETE: {app} opened successfully")
            logging.info(f"[RESPONSE] Generated: {response}")
            print(f"[RESPONSE] Generated: {response}")
            update_history(f"You: {command}\nFriday: {response}")
            return response

    # ---------- SHORTCUT ----------
    if itype == "shortcut":
        action = intent.get("action")
        action_lower = (action or "").lower()
        command_lower_for_shortcut = command_lower
        
        # Special handling for fullscreen commands
        # If user says "full screen" or "fullscreen", check if we're on YouTube first
        if ("fullscreen" in action_lower or "fullscreen" in command_lower_for_shortcut or 
            "full screen" in command_lower_for_shortcut):
            # If on YouTube, use YouTube fullscreen function
            if SESSION.get("site") == "youtube" and SESSION.get("app") == "chrome":
                logging.info("[AGENT] Fullscreen command detected on YouTube, routing to YouTube handler")
                logging.info("[ACTION] Executing YouTube fullscreen...")
                print("[ACTION] Executing YouTube fullscreen...")
                if fullscreen():
                    response = "Entered fullscreen"
                    logging.info("[ACTION] YouTube fullscreen: SUCCESS")
                else:
                    response = "Failed to enter fullscreen"
                    logging.warning("[ACTION] YouTube fullscreen: FAILED")
                logging.info(f"[RESPONSE] Generated: {response}")
                print(f"[RESPONSE] Generated: {response}")
                update_history(f"You: {command}\nFriday: {response}")
                return response
            # Otherwise, use general fullscreen shortcut (F11)
            else:
                logging.info("[ACTION] Executing general fullscreen shortcut (F11)...")
                print("[ACTION] Executing general fullscreen shortcut (F11)...")
                if run_shortcut("fullscreen", safe=True):
                    response = "Entered fullscreen"
                    logging.info("[ACTION] Fullscreen shortcut: SUCCESS")
                else:
                    response = "Failed to enter fullscreen"
                    logging.warning("[ACTION] Fullscreen shortcut: FAILED")
                logging.info(f"[RESPONSE] Generated: {response}")
                print(f"[RESPONSE] Generated: {response}")
                update_history(f"You: {command}\nFriday: {response}")
                return response
        
        # Try direct shortcut first (if action is already a shortcut name)
        if action and action in SHORTCUTS:
            if run_shortcut(action, safe=True):
                response = f"{action.replace('_', ' ')} done"
                update_history(f"You: {command}\nFriday: {response}")
                return response
            else:
                return f"Failed to execute {action.replace('_', ' ')}"

        # Natural language variants
        if "open new tab" in command_lower or "new tab" == command_lower.strip():
            if run_shortcut("new_tab", safe=True):
                response = "Opened new tab"
                update_history(f"You: {command}\nFriday: {response}")
                return response
            else:
                return "Failed to open new tab"
        
        # Use shortcut intelligence for natural language commands
        try:
            from shortcut_intelligence import intelligently_execute_shortcut
            result = intelligently_execute_shortcut(command)
            
            if result["success"]:
                response = result["message"]
                update_history(f"You: {command}\nFriday: {response}")
                return response
            else:
                # Fallback: try to extract action from intent if available
                if action and action.replace(" ", "_") in SHORTCUTS:
                    action_normalized = action.replace(" ", "_")
                    if run_shortcut(action_normalized, safe=True):
                        response = f"{action} done"
                        update_history(f"You: {command}\nFriday: {response}")
                        return response
                
                return result.get("message", "Shortcut not supported")
        except Exception as e:
            logging.error(f"Shortcut intelligence error: {e}")
            return "Could not determine shortcut to execute"

    # ---------- BROWSER ----------
    if itype == "browser":
        try:
            chrome_opened = False
            if SESSION.get("app") != "chrome":
                # Open Chrome directly without minimizing all windows
                # This prevents Chrome from being minimized after opening
                logging.info("[AGENT] Opening Chrome...")
                open_app_via_search("chrome")
                time.sleep(4.0)  # Increased wait for Chrome to fully open and load
                
                # CRITICAL: Maximize Chrome FIRST before clicking anywhere
                # If Chrome opens in a small window, clicking at y=50 might hit the close button
                logging.info("[AGENT] Maximizing Chrome before any clicks...")
                safe_maximize_if_needed()
                time.sleep(0.5)  # Wait for maximize animation
                
                # CRITICAL: Actively focus Chrome window after launch
                logging.info("[AGENT] Actively focusing Chrome window...")
                if not focus_app_window("chrome", timeout=3.0):
                    logging.warning("[AGENT] Failed to focus Chrome, attempting to reopen...")
                    open_app_via_search("chrome")
                    time.sleep(3.0)
                    focus_app_window("chrome", timeout=3.0)
                
                # Verify Chrome is focused
                if not verify_window_focused("chrome"):
                    logging.warning("[AGENT] Chrome focus verification failed, but continuing...")
                
                # Maximize Chrome if needed
                safe_maximize_if_needed()
                time.sleep(0.5)
                
                # Verify Chrome is still open by checking window
                try:
                    from smart_click import get_active_window_info
                    window_info = get_active_window_info()
                    if window_info and ("chrome" in window_info.get("title", "").lower() or window_info.get("is_browser")):
                        logging.info(f"[AGENT] Chrome is open and focused: {window_info.get('title')}")
                    else:
                        logging.warning("[AGENT] Chrome window not detected after opening")
                except Exception as e:
                    logging.debug(f"[AGENT] Window check failed: {e}")
                
                SESSION["app"] = "chrome"
                SESSION["site"] = None
                chrome_opened = True
            else:
                # Chrome is already open, just focus it
                screen_width, screen_height = pyautogui.size()
                pyautogui.click(screen_width // 2, 50)  # Click in address bar area
                time.sleep(0.3)
                
                # Maximize Chrome if not already maximized
                safe_maximize_if_needed()

            steps = intent.get("steps", [])
            logging.info(f"[AGENT] Browser intent steps: {steps}")
            print(f"[AGENT] Browser intent steps: {steps}")
            
            if steps:
                # Ensure Chrome is still focused before executing steps
                if chrome_opened:
                    # Give Chrome a moment to be fully ready
                    time.sleep(1.0)  # Increased wait
                    # Click in address bar area to ensure focus (safe area)
                    screen_width, screen_height = pyautogui.size()
                    pyautogui.click(screen_width // 2, 50)  # Top center (address bar area)
                    time.sleep(0.5)
                
                for i, step in enumerate(steps):
                    logging.info(f"[AGENT] Processing step {i+1}/{len(steps)}: {step}")
                    print(f"[AGENT] Processing step {i+1}/{len(steps)}: {step}")
                    act = step.get("action")

                    if act == "search":
                        query = step.get("query", "")
                        if not query:
                            logging.warning(f"[AGENT] Search step has no query: {step}")
                            print(f"[AGENT] WARNING: Search step has no query: {step}")
                            continue
                        
                        logging.info(f"[ACTION] Browser search action: query='{query}'")
                        print(f"[ACTION] Browser search action: query='{query}'")
                        
                        # Ensure Chrome is focused before searching
                        # Click in address bar area (safe, won't close Chrome)
                        screen_width, screen_height = pyautogui.size()
                        pyautogui.click(screen_width // 2, 50)  # Top center (address bar area)
                        time.sleep(0.3)
                        
                        # Check if query looks like a URL (contains domain extensions)
                        is_url = (query.startswith("http") or 
                                 any(ext in query.lower() for ext in [".com", ".org", ".net", ".edu", ".gov", ".io", ".co", ".uk", ".in"]))
                        
                        # Priority 1: Check if query contains "youtube" to navigate to YouTube
                        query_lower = query.lower()
                        if "youtube" in query_lower:
                            logging.info("[ACTION] Navigating to YouTube...")
                            print("[ACTION] Navigating to YouTube...")
                            chrome_search("youtube.com")
                            SESSION["site"] = "youtube"
                            # Only search within YouTube if there's meaningful content beyond "youtube"
                            # e.g., "youtube songs" → search "songs" within YouTube
                            # But "youtube" or "youtube.com" → just navigate, don't search
                            clean = query_lower.replace("youtube.com", "").replace("youtube", "").strip()
                            # Remove common separators and check if there's actual content
                            clean = clean.strip(".,- ").strip()
                            # Only search if cleaned query has meaningful content (more than just ".com" or empty)
                            if clean and len(clean) > 0 and clean not in [".com", ".org", ".net"]:
                                logging.info(f"[ACTION] Searching within YouTube: '{clean}'")
                                print(f"[ACTION] Searching within YouTube: '{clean}'")
                                search_youtube(clean)
                        # Priority 2: If it's a URL, always use chrome_search (even if on YouTube)
                        elif is_url:
                            logging.info(f"[ACTION] Navigating to URL: {query}")
                            print(f"[ACTION] Navigating to URL: {query}")
                            chrome_search(query)
                            # Clear YouTube context when navigating to a different URL
                            SESSION["site"] = None
                        # Priority 3: Only use search_youtube if we're on YouTube AND query is NOT a URL
                        elif SESSION.get("site") == "youtube":
                            # User wants to search within YouTube (not navigate to a URL)
                            logging.info(f"[ACTION] Searching within YouTube: '{query}'")
                            print(f"[ACTION] Searching within YouTube: '{query}'")
                            search_youtube(query)
                        # Priority 4: Default to Chrome search for anything else
                        else:
                            logging.info(f"[ACTION] Chrome search: '{query}'")
                            print(f"[ACTION] Chrome search: '{query}'")
                            chrome_search(query)
                            SESSION["site"] = None

                    elif act == "play":
                        logging.info("[ACTION] Playing first video...")
                        print("[ACTION] Playing first video...")
                        play_first_video()
                        logging.info("[ACTION] Play first video: EXECUTED")

                    elif act in ("pause", "resume"):
                        logging.info(f"[ACTION] {act.capitalize()} video...")
                        print(f"[ACTION] {act.capitalize()} video...")
                        pause_resume()
                        logging.info(f"[ACTION] {act.capitalize()}: EXECUTED")

                    elif act == "volume_up":
                        logging.info("[ACTION] Increasing volume...")
                        print("[ACTION] Increasing volume...")
                        volume_up()
                        logging.info("[ACTION] Volume up: EXECUTED")

                    elif act == "volume_down":
                        logging.info("[ACTION] Decreasing volume...")
                        print("[ACTION] Decreasing volume...")
                        volume_down()
                        logging.info("[ACTION] Volume down: EXECUTED")

                    elif act in ("mute", "unmute"):
                        logging.info(f"[ACTION] {act.capitalize()}...")
                        print(f"[ACTION] {act.capitalize()}...")
                        mute_unmute()
                        logging.info(f"[ACTION] {act.capitalize()}: EXECUTED")

                    time.sleep(0.4)

                response = "Done"
            else:
                # Just opening Chrome without any steps
                logging.info("[AGENT] No steps found in browser intent - just opening Chrome")
                print("[AGENT] No steps found in browser intent - just opening Chrome")
                if chrome_opened:
                    response = "Chrome opened"
                else:
                    response = "Chrome is already open"
            
            logging.info(f"[RESPONSE] Generated: {response}")
            print(f"[RESPONSE] Generated: {response}")
            update_history(f"You: {command}\nFriday: {response}")
            return response
        except Exception as e:
            logging.error(f"[AGENT] Browser intent error: {e}")
            import traceback
            logging.error(traceback.format_exc())
            print(f"[AGENT] ERROR: Browser intent error: {e}")
            error_response = f"Error executing browser command: {str(e)}"
            logging.info(f"[RESPONSE] Error response: {error_response}")
            print(f"[RESPONSE] Error response: {error_response}")
            update_history(f"You: {command}\nFriday: {error_response}")
            return error_response

    # ---------- YOUTUBE CONTROLS ----------
    if itype == "youtube":
        # Ensure we're on YouTube
        if SESSION.get("site") != "youtube" or SESSION.get("app") != "chrome":
            # Open Chrome and navigate to YouTube if not already there
            if SESSION.get("app") != "chrome":
                # DO NOT use minimize_all() - it uses Win+D toggle which can close apps
                logging.info("[AGENT] Opening Chrome for YouTube...")
                open_app_via_search("chrome")
                time.sleep(4.0)  # Wait for Chrome to fully open
                
                # DON'T use maximize_current() - it might cause issues
                # Just ensure Chrome is focused by clicking in a safe area
                screen_width, screen_height = pyautogui.size()
                pyautogui.click(screen_width // 2, 50)  # Top center (address bar area)
                time.sleep(0.5)
                
                SESSION["app"] = "chrome"
                
                # Maximize Chrome if not already maximized
                safe_maximize_if_needed()
            
            if SESSION.get("site") != "youtube":
                chrome_search("youtube.com")
                time.sleep(2)
                SESSION["site"] = "youtube"
        
        action = intent.get("action")
        action_lower = command_lower
        
        try:
            # Ensure regex module bound (avoid rare UnboundLocalError on re)
            import re as _re

            # Playback Control
            # Check for "next" and "previous" FIRST before "play" to avoid conflicts
            # e.g., "play next video" should be treated as "next", not "play"
            
            if action == "next" or "next video" in action_lower or ("next" in action_lower and "video" in action_lower):
                if next_video():
                    response = "Next video"
                else:
                    response = "Failed to go to next video"
            
            elif action == "previous" or "previous video" in action_lower or ("previous" in action_lower and "video" in action_lower):
                if previous_video():
                    response = "Previous video"
                else:
                    response = "Failed to go to previous video"
            
            elif action == "play" or ("play" in action_lower and "next" not in action_lower and "previous" not in action_lower):
                # Differentiate between:
                # 1. "play the video" or just "play" → resume/play current video (from_search=False)
                # 2. "play first video" / "play 1st video" / "play 1 video" → play from search results (from_search=True, nth=1)
                # 3. "play second/third/nth video" → play from search results (from_search=True, nth=X)
                
                command_lower_for_play = command_lower
                
                # Check for explicit ordinal/number indicators in the command
                ordinal_words = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth"]
                ordinal_suffixes = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th"]
                
                # Check if command explicitly mentions a video number/position
                has_ordinal_word = any(ord in command_lower_for_play for ord in ordinal_words)
                has_ordinal_suffix = any(suffix in command_lower_for_play for suffix in ordinal_suffixes)
                
                # Extract explicit numbers (but ignore if it's just "play" alone)
                numbers = _re.findall(r'\b(\d+)\b', command_lower_for_play)
                has_explicit_number = len(numbers) > 0 and not (len(command_lower_for_play.strip().split()) <= 2)
                
                # Check for phrases like "play first video", "play second video", "play nth video"
                # But NOT "play the video" (which should resume current)
                is_play_nth_pattern = (
                    has_ordinal_word or 
                    has_ordinal_suffix or 
                    (has_explicit_number and any(word in command_lower_for_play for word in ["video", "result", "search"]))
                )
                
                # Exclude "play the video" from being treated as nth video
                is_play_the_video = "play the video" in command_lower_for_play or command_lower_for_play.strip() == "play"
                
                if is_play_nth_pattern and not is_play_the_video:
                    # Playing from search results (specific video position)
                    nth = intent.get("nth", 1)
                    
                    # Extract number from command with better logic
                    if "first" in command_lower_for_play or "1st" in command_lower_for_play:
                        nth = 1
                    elif "second" in command_lower_for_play or "2nd" in command_lower_for_play:
                        nth = 2
                    elif "third" in command_lower_for_play or "3rd" in command_lower_for_play:
                        nth = 3
                    elif "fourth" in command_lower_for_play or "4th" in command_lower_for_play:
                        nth = 4
                    elif "fifth" in command_lower_for_play or "5th" in command_lower_for_play:
                        nth = 5
                    elif numbers:
                        # Use the first number found
                        nth = int(numbers[0])
                        # Validate nth is reasonable (1-20)
                        nth = max(1, min(20, nth))
                    else:
                        # Default to 1st if we detected ordinal pattern but couldn't parse it
                        nth = 1
                    
                    logging.info(f"[AGENT] Playing video {nth} from search results: {command}")
                    if play_video(nth, from_search=True):
                        response = f"Playing {nth} video from search results"
                    else:
                        response = "Failed to play video"
                else:
                    # Just "play" or "play the video" - resume/play current video
                    logging.info(f"[AGENT] Resuming/playing current video: {command}")
                    if play_video(1, from_search=False):
                        response = "Playing video"
                    else:
                        response = "Failed to play video"
            
            elif action == "pause" or ("pause" in action_lower and "resume" not in action_lower):
                if pause_video():
                    response = "Video paused"
                else:
                    response = "Failed to pause video"
            
            elif action == "resume" or ("resume" in action_lower):
                if resume_video():
                    response = "Video resumed"
                else:
                    response = "Failed to resume video"
            
            elif action == "replay" or "replay" in action_lower:
                if replay_video():
                    response = "Video replayed"
                else:
                    response = "Failed to replay video"
            
            elif action == "fast_forward" or "fast forward" in action_lower or "forward" in action_lower:
                seconds = intent.get("seconds", 10)
                # Extract seconds from command
                numbers = _re.findall(r'\d+', command_lower)
                if numbers:
                    seconds = int(numbers[0])
                elif "30" in command_lower or "thirty" in action_lower:
                    seconds = 30
                
                if fast_forward(seconds):
                    response = f"Fast forwarded {seconds} seconds"
                else:
                    response = "Failed to fast forward"
            
            elif action == "rewind" or "rewind" in action_lower:
                seconds = intent.get("seconds", 10)
                # Extract seconds from command
                numbers = _re.findall(r'\d+', command_lower)
                if numbers:
                    seconds = int(numbers[0])
                elif "30" in command_lower or "thirty" in action_lower:
                    seconds = 30
                
                if rewind(seconds):
                    response = f"Rewound {seconds} seconds"
                else:
                    response = "Failed to rewind"
            
            # Audio Control
            elif action == "volume_up" or ("increase" in action_lower and "volume" in action_lower):
                if increase_volume():
                    response = "Volume increased"
                else:
                    response = "Failed to increase volume"
            
            elif action == "volume_down" or ("decrease" in action_lower and "volume" in action_lower):
                if decrease_volume():
                    response = "Volume decreased"
                else:
                    response = "Failed to decrease volume"
            
            elif action == "set_volume" or ("set volume" in action_lower or "volume to" in action_lower or ("volume" in action_lower and ("percent" in action_lower or "%" in command_lower or any(char.isdigit() for char in command_lower)))):
                percent = intent.get("percent", 50)
                
                # Extract percentage from command - look for numbers
                numbers = re.findall(r'\d+', command_lower)
                if numbers:
                    # Take the first number found (should be the percentage)
                    percent = int(numbers[0])
                    # Ensure it's within valid range
                    percent = max(0, min(100, percent))
                else:
                    # Fallback to intent or default
                    percent = max(0, min(100, percent))
                
                logging.info(f"[AGENT] Setting volume to {percent}% from command: {command}")
                if set_volume_percent(percent):
                    response = f"Volume set to {percent}%"
                else:
                    response = "Failed to set volume"
            
            elif action == "max_volume" or "max volume" in action_lower:
                if max_volume():
                    response = "Volume set to maximum"
                else:
                    response = "Failed to set max volume"
            
            elif action == "mute" or ("mute" in action_lower and "unmute" not in action_lower):
                if mute_video():
                    response = "Video muted"
                else:
                    response = "Failed to mute video"
            
            elif action == "silent_mode" or "silent" in action_lower:
                if silent_mode():
                    response = "Silent mode activated"
                else:
                    response = "Failed to activate silent mode"
            
            # Screen & Player Modes
            elif action == "fullscreen" or "fullscreen" in action_lower or "go fullscreen" in action_lower:
                if fullscreen():
                    response = "Entered fullscreen"
                else:
                    response = "Failed to enter fullscreen"
            
            elif action == "exit_fullscreen" or "exit fullscreen" in action_lower:
                if exit_fullscreen():
                    response = "Exited fullscreen"
                else:
                    response = "Failed to exit fullscreen"
            
            elif action == "theater_mode" or "theater" in action_lower:
                if theater_mode():
                    response = "Theater mode toggled"
                else:
                    response = "Failed to toggle theater mode"
            
            elif action == "picture_in_picture" or "picture in picture" in action_lower or "pip" in action_lower:
                if picture_in_picture():
                    response = "Picture-in-picture toggled"
                else:
                    response = "Failed to toggle picture-in-picture"
            
            elif action == "mini_player" or "mini player" in action_lower:
                if mini_player():
                    response = "Mini player toggled"
                else:
                    response = "Failed to toggle mini player"
            
            # Playback Settings
            elif action == "increase_speed" or ("increase" in action_lower and "speed" in action_lower):
                if increase_speed():
                    response = "Playback speed increased"
                else:
                    response = "Failed to increase speed"
            
            elif action == "decrease_speed" or ("decrease" in action_lower and "speed" in action_lower):
                if decrease_speed():
                    response = "Playback speed decreased"
                else:
                    response = "Failed to decrease speed"
            
            elif action == "set_speed" or ("speed" in action_lower and ("x" in command_lower or "1." in command_lower or "2x" in command_lower)):
                speed = intent.get("speed", 1.25)
                # Extract speed from command (e.g., "1.25x", "1.5x", "2x")
                speed_match = re.search(r'(\d+\.?\d*)x?', command_lower)
                if speed_match:
                    speed = float(speed_match.group(1))
                
                if set_speed(speed):
                    response = f"Speed set to {speed}x"
                else:
                    response = "Failed to set speed"
            
            elif action == "reset_speed" or ("reset" in action_lower and "speed" in action_lower):
                if reset_speed():
                    response = "Speed reset to normal"
                else:
                    response = "Failed to reset speed"
            
            # YouTube Navigation
            elif action == "search" and intent.get("query"):
                query = intent.get("query")
                if search_youtube(query):
                    response = f"Searched YouTube for: {query}"
                else:
                    response = "Failed to search YouTube"
            
            elif action == "open_comments" or "comments" in action_lower:
                if open_comments():
                    response = "Opened comments"
                else:
                    response = "Failed to open comments"
            
            elif action == "scroll_comments" or ("scroll" in action_lower and "comments" in action_lower):
                if scroll_comments():
                    response = "Scrolled comments"
                else:
                    response = "Failed to scroll comments"
            
            elif action == "scroll_to_top" or "scroll to top" in action_lower:
                if scroll_to_top():
                    response = "Scrolled to top"
                else:
                    response = "Failed to scroll to top"
            
            elif action == "like" or ("like" in action_lower and "dislike" not in action_lower):
                if like_video():
                    response = "Liked video"
                else:
                    response = "Failed to like video"
            
            elif action == "dislike" or "dislike" in action_lower:
                if dislike_video():
                    response = "Disliked video"
                else:
                    response = "Failed to dislike video"
            
            else:
                response = "YouTube action not recognized"
            
            update_history(f"You: {command}\nFriday: {response}")
            return response
            
        except Exception as e:
            logging.error(f"YouTube control error: {e}")
            response = f"Error controlling YouTube: {str(e)}"
            update_history(f"You: {command}\nFriday: {response}")
            return response

    # ---------- FILE OPERATIONS ----------
    if itype == "file":
        for step in intent.get("steps", []):
            action = step.get("action")

            if action == "create_folder":
                create_folder(step.get("name"))

            elif action == "create_file":
                create_file(step.get("path"))

            elif action == "write":
                write_file(step.get("path"), step.get("content"))

            elif action == "delete":
                delete_path(step.get("path"))

            elif action == "open_folder":
                folder_name = step.get("name") or step.get("path")
                if folder_name:
                    try:
                        open_folder(folder_name)
                    except Exception as e:
                        logging.error(f"Error opening folder: {e}")
                        return f"Could not open folder '{folder_name}'"

            elif action == "open_file":
                file_path = step.get("path")
                if file_path:
                    try:
                        open_file(file_path)
                    except Exception as e:
                        logging.error(f"Error opening file: {e}")
                        return f"Could not open file '{file_path}'"

        response = "File operation completed"
        update_history(f"You: {command}\nFriday: {response}")
        return response

    # ---------- SYSTEM VOLUME CONTROL ----------
    if itype == "system_volume":
        action = intent.get("action")
        action_lower = command_lower
        
        try:
            if action == "volume_up" or ("increase" in action_lower and "volume" in action_lower):
                if increase_system_volume():
                    response = "Volume increased"
                else:
                    response = "Failed to increase volume"
            
            elif action == "volume_down" or ("decrease" in action_lower and "volume" in action_lower):
                if decrease_system_volume():
                    response = "Volume decreased"
                else:
                    response = "Failed to decrease volume"
            
            elif action == "mute" or "mute" in action_lower:
                if toggle_system_mute():
                    response = "Mute toggled"
                else:
                    response = "Failed to toggle mute"
            
            elif action == "set_volume" or ("set volume" in action_lower or "volume to" in action_lower):
                percent = intent.get("percent", 50)
                
                # Extract percentage from command
                numbers = re.findall(r'\d+', command_lower)
                if numbers:
                    percent = int(numbers[0])
                    percent = max(0, min(100, percent))
                
                logging.info(f"[AGENT] Setting system volume to {percent}%")
                if set_system_volume(percent):
                    response = f"Volume set to {percent}%"
                else:
                    response = "Failed to set volume"
            
            else:
                response = "Volume action not recognized"
            
            update_history(f"You: {command}\nFriday: {response}")
            return response
            
        except Exception as e:
            logging.error(f"System volume control error: {e}")
            response = f"Error controlling volume: {str(e)}"
            update_history(f"You: {command}\nFriday: {response}")
            return response

    # ---------- WHATSAPP ----------
    if itype == "whatsapp":
        # First check if WhatsApp desktop app is installed
        from app_launcher import is_app_installed
        has_desktop_app = is_app_installed("whatsapp")
        
        if has_desktop_app:
            # Try to open desktop app first
            logging.info("[AGENT] WhatsApp desktop app detected, attempting to open...")
            try:
                open_app_via_search("whatsapp")
                time.sleep(3.0)  # Wait for desktop app to open
                
                # Verify desktop app opened by checking window
                try:
                    from smart_click import get_active_window_info
                    window_info = get_active_window_info()
                    if window_info and "whatsapp" in window_info.get("title", "").lower():
                        logging.info(f"[AGENT] WhatsApp desktop app opened: {window_info.get('title')}")
                        SESSION["app"] = "whatsapp"
                        SESSION["site"] = None
                        
                        # Maximize WhatsApp desktop app if not already maximized
                        safe_maximize_if_needed()
                        
                        update_history(f"You: {command}\nFriday: WhatsApp opened")
                        return "WhatsApp opened"
                except Exception as e:
                    logging.debug(f"[AGENT] Window check failed: {e}")
                
                # If we get here, desktop app might not have opened, fall back to web
                logging.info("[AGENT] Desktop app may not have opened, falling back to web version")
            except Exception as e:
                logging.warning(f"[AGENT] Failed to open WhatsApp desktop app: {e}, falling back to web")
        
        # Fall back to web version (Chrome)
        if SESSION.get("app") != "chrome":
            logging.info("[AGENT] Opening Chrome for WhatsApp Web...")
            open_app_via_search("chrome")
            time.sleep(4.0)  # Wait for Chrome to fully open
            
            # DON'T use maximize_current() - it might cause issues
            # Just ensure Chrome is focused by clicking in a safe area
            screen_width, screen_height = pyautogui.size()
            pyautogui.click(screen_width // 2, 50)  # Top center (address bar area)
            time.sleep(0.5)
        
        chrome_search("https://web.whatsapp.com")
        SESSION["app"] = "chrome"
        SESSION["site"] = "whatsapp"
        
        # Maximize Chrome if not already maximized
        safe_maximize_if_needed()
        
        update_history(f"You: {command}\nFriday: WhatsApp opened")
        return "WhatsApp opened"

    # ---------- GMAIL ----------
    if itype == "gmail":
        # First check if Gmail desktop app is installed (Gmail for Windows, Outlook, etc.)
        from app_launcher import is_app_installed
        has_desktop_app = is_app_installed("gmail") or is_app_installed("outlook")
        
        if has_desktop_app:
            # Try to open desktop app first (Gmail app or Outlook)
            logging.info("[AGENT] Gmail/Outlook desktop app detected, attempting to open...")
            try:
                # Try Gmail app first, then Outlook
                app_name = "gmail" if is_app_installed("gmail") else "outlook"
                open_app_via_search(app_name)
                time.sleep(3.0)  # Wait for desktop app to open
                
                # Verify desktop app opened by checking window
                try:
                    from smart_click import get_active_window_info
                    window_info = get_active_window_info()
                    if window_info and ("gmail" in window_info.get("title", "").lower() or 
                                       "outlook" in window_info.get("title", "").lower() or
                                       "mail" in window_info.get("title", "").lower()):
                        logging.info(f"[AGENT] Gmail/Outlook desktop app opened: {window_info.get('title')}")
                        SESSION["app"] = app_name
                        SESSION["site"] = None
                        
                        # Maximize Gmail/Outlook desktop app if not already maximized
                        safe_maximize_if_needed()
                        
                        update_history(f"You: {command}\nFriday: Gmail opened")
                        return "Gmail opened"
                except Exception as e:
                    logging.debug(f"[AGENT] Window check failed: {e}")
                
                # If we get here, desktop app might not have opened, fall back to web
                logging.info("[AGENT] Desktop app may not have opened, falling back to web version")
            except Exception as e:
                logging.warning(f"[AGENT] Failed to open Gmail desktop app: {e}, falling back to web")
        
        # Fall back to web version (Chrome)
        if SESSION.get("app") != "chrome":
            logging.info("[AGENT] Opening Chrome for Gmail Web...")
            open_app_via_search("chrome")
            time.sleep(4.0)  # Wait for Chrome to fully open
            
            # DON'T use maximize_current() - it might cause issues
            # Just ensure Chrome is focused by clicking in a safe area
            screen_width, screen_height = pyautogui.size()
            pyautogui.click(screen_width // 2, 50)  # Top center (address bar area)
            time.sleep(0.5)
        
        chrome_search("https://mail.google.com")
        SESSION["app"] = "chrome"
        SESSION["site"] = "gmail"
        
        # Maximize Chrome if not already maximized
        safe_maximize_if_needed()
        
        update_history(f"You: {command}\nFriday: Gmail opened")
        return "Gmail opened"

    # ---------- PROFILE STORAGE (Store user data for form filling) ----------
    # Handle commands like "store my email as user@example.com" or "remember my name is John Doe"
    if any(pattern in command_lower for pattern in ["store my", "remember my", "save my", "set my"]):
        try:
            from form_intelligence.profile_store import get_profile_store
            profile = get_profile_store()
            
            # Extract field name and value from command
            # Patterns: "store my email as user@example.com", "remember my name is John Doe", etc.
            import re
            
            # Try to match "store/remember/save/set my <field> as/is <value>"
            patterns = [
                r'(?:store|remember|save|set)\s+my\s+(\w+)\s+(?:as|is)\s+(.+)',
                r'(?:store|remember|save|set)\s+(\w+)\s+(?:as|is)\s+(.+)',
            ]
            
            field_key = None
            field_value = None
            
            for pattern in patterns:
                match = re.search(pattern, command_lower)
                if match:
                    field_key = match.group(1).strip()
                    field_value = match.group(2).strip()
                    break
            
            if field_key and field_value:
                success = profile.set(field_key, field_value)
                if success:
                    response = f"Stored your {field_key}"
                    logging.info(f"[PROFILE] Stored {field_key} via voice command")
                else:
                    response = f"Could not store {field_key} (may be a blocked field like password)"
                update_history(f"You: {command}\nFriday: {response}")
                return response
            else:
                response = "I couldn't understand what to store. Try: 'store my email as user@example.com'"
                update_history(f"You: {command}\nFriday: {response}")
                return response
                
        except Exception as e:
            logging.error(f"Profile storage error: {e}")
            response = f"Error storing profile data: {str(e)}"
            update_history(f"You: {command}\nFriday: {response}")
            return response

    # ---------- FORM FILLING (Check BEFORE write handler) ----------
    # Check if command is about filling forms - this must come before write handler
    # Also check if intent was misclassified as "write" but command contains form keywords
    form_keywords = ["fill form", "fill this form", "auto fill", "autofill", "fill the form", "fill", "autofill form"]
    is_form_command = any(keyword in command_lower for keyword in form_keywords)
    
    # If command contains form keywords OR intent is write but command is about forms, handle as form fill
    if is_form_command or (itype == "write" and any(keyword in command_lower for keyword in ["form", "fill"])):
        try:
            logging.info("[AGENT] Form filling command detected")
            
            # Define callbacks for form intelligence
            def ask_user(field_name: str) -> str:
                """Ask user for a field value."""
                question = f"This form needs your {field_name}. What should I enter?"
                speak(question)
                # For now, return empty (would need voice/text input integration)
                # TODO: Integrate with voice/text input system
                logging.info(f"[FORM] Asked user for: {field_name}")
                return ""  # Placeholder - needs actual user input
            
            # Track which field we're on (for Tab navigation) and field info map
            # Use list to make it mutable in nested functions
            _field_index = [0]
            _field_info_map = {}  # Map field_key -> field_info
            
            def fill_field(field_key: str, value: str, field_info: dict = None) -> bool:
                """Fill a field using DOM (if available) or keyboard typing (fallback)."""
                try:
                    import pyautogui
                    import time
                    
                    logging.info(f"[FORM] Filling field '{field_key}' with value: {value[:50]}...")
                    
                    # Get field_info if available (passed as param or from map)
                    if not field_info:
                        field_info = _field_info_map.get(field_key)
                    
                    # PRIORITY 1: Try DOM-based filling (if we're in a browser and have field selectors)
                    if field_info and SESSION.get("app") in ["chrome", "edge", "brave"]:
                        try:
                            from form_intelligence.browser_form_detection import _get_active_browser_page
                            page = _get_active_browser_page()
                            
                            if page and field_info.get("name") or field_info.get("id"):
                                # Try to find and fill field via DOM
                                selector = None
                                if field_info.get("id"):
                                    selector = f"#{field_info['id']}"
                                elif field_info.get("name"):
                                    selector = f"[name='{field_info['name']}']"
                                
                                if selector:
                                    try:
                                        element = page.query_selector(selector)
                                        if element:
                                            # Clear and fill via DOM
                                            element.fill("")  # Clear
                                            element.fill(value)  # Fill
                                            time.sleep(0.2)
                                            # Trigger input/change events safely without string interpolation
                                            try:
                                                page.evaluate(
                                                    """(sel) => {
                                                        const el = document.querySelector(sel);
                                                        if (el) {
                                                            el.dispatchEvent(new Event('input', { bubbles: true }));
                                                            el.dispatchEvent(new Event('change', { bubbles: true }));
                                                        }
                                                    }""",
                                                    selector,
                                                )
                                            except Exception as ev_err:
                                                logging.debug(f"[FORM] Event dispatch skipped: {ev_err}")
                                            logging.info(f"[FORM] Successfully filled {field_key} via DOM")
                                            _field_index[0] += 1
                                            return True
                                    except Exception as e:
                                        logging.debug(f"[FORM] DOM fill failed, falling back to keyboard: {e}")
                        except Exception as e:
                            logging.debug(f"[FORM] DOM detection not available, using keyboard: {e}")
                    
                    # PRIORITY 2: Use coordinates from OCR if available
                    if field_info and field_info.get("coordinates"):
                        try:
                            coords = field_info.get("coordinates")
                            if isinstance(coords, dict):
                                x = coords.get("x", 0)
                                y = coords.get("y", 0)
                                # Click slightly below/right of label to hit input field
                                click_x = x + 10
                                click_y = y + 40
                                logging.info(f"[FORM] Clicking at coordinates ({click_x}, {click_y}) to focus field")
                                pyautogui.click(click_x, click_y)
                                time.sleep(0.3)
                            elif isinstance(coords, (list, tuple)) and len(coords) >= 2:
                                click_x = coords[0] + 10
                                click_y = coords[1] + 40
                                logging.info(f"[FORM] Clicking at coordinates ({click_x}, {click_y}) to focus field")
                                pyautogui.click(click_x, click_y)
                                time.sleep(0.3)
                        except Exception as e:
                            logging.warning(f"[FORM] Could not use coordinates, falling back to Tab navigation: {e}")
                    
                    # PRIORITY 3: Use Tab navigation (keyboard fallback)
                    if not (field_info and field_info.get("coordinates")):
                        if _field_index[0] == 0:
                            # First field - click in center to focus form
                            screen_width, screen_height = pyautogui.size()
                            pyautogui.click(screen_width // 2, screen_height // 2)
                            time.sleep(0.2)
                            pyautogui.press("tab")
                            time.sleep(0.2)
                        else:
                            pyautogui.press("tab")
                            time.sleep(0.2)
                    
                    # Clear and type
                    pyautogui.hotkey("ctrl", "a")
                    time.sleep(0.1)
                    pyautogui.press("delete")
                    time.sleep(0.1)
                    
                    logging.info(f"[FORM] Typing value for {field_key}...")
                    pyautogui.write(value, interval=0.05)
                    time.sleep(0.2)
                    
                    _field_index[0] += 1
                    time.sleep(0.1)
                    
                    logging.info(f"[FORM] Successfully filled {field_key}")
                    return True
                except Exception as e:
                    logging.error(f"[FORM] Error filling field {field_key}: {e}")
                    import traceback
                    logging.error(traceback.format_exc())
                    return False
            
            # Create a wrapper that captures field_info before calling fill_field
            def fill_field_with_info(field_key: str, value: str, field_info: dict = None) -> bool:
                """Wrapper that captures field_info and calls fill_field."""
                if field_info:
                    _field_info_map[field_key] = field_info
                return fill_field(field_key, value)
            
            def confirm_action(message: str) -> bool:
                """Confirm an action with user."""
                speak(message)
                # For now, auto-confirm (would need voice/text input integration)
                # TODO: Integrate with voice/text input system
                logging.info(f"[FORM] Confirmation requested: {message}")
                return True  # Placeholder - needs actual user confirmation
            
            # Reset state before form filling
            _field_index[0] = 0
            _field_info_map.clear()
            
            # Execute form intelligence (use wrapper to capture field_info)
            result = fill_form_intelligently(
                ask_user_callback=ask_user,
                fill_callback=fill_field_with_info,
                confirm_callback=confirm_action,
            )
            
            if result.get("success"):
                response = result.get("message", "Form filled successfully")
            else:
                response = result.get("message", "Could not fill form")
            
            update_history(f"You: {command}\nFriday: {response}")
            return response
            
        except Exception as e:
            logging.error(f"Form filling error: {e}")
            response = f"Error filling form: {str(e)}"
            update_history(f"You: {command}\nFriday: {response}")
            return response

    # ---------- WRITE / TYPE INTO INPUT FIELD ----------
    if itype == "write":
        # Check if this is actually a file operation (has steps with file paths)
        steps = intent.get("steps", [])
        if steps:
            # This is a file operation, route to file handler
            logging.info(f"[AGENT] Write intent has file steps, routing to file handler: {steps}")
            itype = "file"
            intent["type"] = "file"
        
        # If it's now a file operation, handle it
        if itype == "file":
            file_path = None
            target_folder = None
            content_to_write = None
            should_generate = False
            content_request = None
            
            # First pass: collect all information from steps
            for step in steps:
                action = step.get("action")
                
                if action == "create_file":
                    file_path = step.get("path")
                
                elif action == "write":
                    file_path = step.get("path", file_path)  # Use path from write step if available
                    content_to_write = step.get("content")
                    should_generate = step.get("generate", False)
                    # If generate flag is missing but no content provided, check if we need to generate
                    if not should_generate and not content_to_write:
                        # Check command for generation keywords (poem, quote, story, etc.)
                        generation_keywords = ["poem", "quote", "story", "essay", "article", "letter", "email"]
                        if any(keyword in command.lower() for keyword in generation_keywords):
                            should_generate = True
                            logging.info(f"[AGENT] Detected generation keyword in command, enabling content generation")
                
                elif action == "move_file":
                    # Handle move_file action - get target folder
                    move_path = step.get("path")
                    target_folder = step.get("to")
                    # Don't construct path here - do it after all steps are processed
            
            # Extract content request from command if generate is True OR if no content provided
            # Always try to extract content request if we have a file path but no content
            if not content_to_write and file_path:
                command_lower = command.lower()
                import re
                import os
                # Extract the content request (e.g., "a poem" from "write a poem in notes.txt")
                # Find where "in" appears before the filename
                # Pattern: "write X in filename" or "write X in filename in folder"
                # We want to extract X
                pattern = r'write\s+(.+?)\s+in\s+'
                match = re.search(pattern, command_lower)
                if match:
                    content_request = match.group(1).strip()
                else:
                    # Fallback: just remove "write" prefix and file path parts
                    content_request = command_lower.replace("write", "").strip()
                    # Remove file path parts
                    if file_path:
                        filename = os.path.basename(file_path)
                        content_request = content_request.replace(f"in {filename}", "").strip()
                        # Remove folder name if present in path
                        if "/" in file_path or "\\" in file_path:
                            folder_name = os.path.dirname(file_path).replace("\\", "/").split("/")[-1]
                            content_request = content_request.replace(f"in {folder_name}", "").strip()
                        if target_folder:
                            content_request = content_request.replace(f"in {target_folder}", "").strip()
                
                # If we extracted a content request and should_generate wasn't set, set it now
                if content_request and not should_generate:
                    # Check if it's a generation request (poem, quote, story, code, html, etc.)
                    generation_keywords = ["poem", "quote", "story", "essay", "article", "letter", "email", 
                                          "code", "html", "css", "javascript", "python", "script", "program"]
                    if any(keyword in content_request.lower() for keyword in generation_keywords):
                        should_generate = True
                        logging.info(f"[AGENT] Content request detected, enabling generation: {content_request}")
                    # Also check command itself for generation keywords
                    elif any(keyword in command_lower for keyword in generation_keywords):
                        should_generate = True
                        logging.info(f"[AGENT] Generation keyword found in command, enabling generation")
                
                logging.info(f"[AGENT] Extracted content request: '{content_request}', should_generate: {should_generate}")
            
            # Construct final file path AFTER processing all steps
            if target_folder:
                # If we have a target_folder from move_file, construct full path
                import os
                if file_path:
                    # Extract just the filename if file_path has a directory
                    original_file_path = file_path
                    filename = os.path.basename(file_path)
                    # Construct full path: folder/filename
                    file_path = os.path.join(target_folder, filename)
                    logging.info(f"[AGENT] Constructed file path with folder: {file_path} (from target_folder: {target_folder}, original file_path: {original_file_path})")
                else:
                    # If no file_path yet, use target_folder as base (shouldn't happen, but handle it)
                    logging.warning(f"[AGENT] target_folder set but no file_path: {target_folder}")
            
            # If we have a file path, write to file
            if file_path:
                try:
                    # Open the file first (as user requested)
                    logging.info(f"[AGENT] Opening file before writing: {file_path}")
                    try:
                        open_file(file_path)
                        time.sleep(1.0)  # Wait for file to open
                    except Exception as e:
                        logging.warning(f"[AGENT] Could not open file {file_path}, will create/write anyway: {e}")
                        # File might not exist yet, that's okay
                    
                    # Generate content if needed
                    # Check if we need to generate content (either flag is set OR no content provided but command has generation keywords)
                    generation_keywords = ["poem", "quote", "story", "essay", "article", "letter", "email", 
                                         "code", "html", "css", "javascript", "python", "script", "program"]
                    needs_generation = should_generate or (not content_to_write and any(keyword in command.lower() for keyword in generation_keywords))
                    
                    if needs_generation:
                        # If content_request is not set, extract it from command
                        if not content_request:
                            command_lower = command.lower()
                            import re
                            # Pattern: "write X in filename" or "write X in filename in folder"
                            pattern = r'write\s+(.+?)\s+in\s+'
                            match = re.search(pattern, command_lower)
                            if match:
                                content_request = match.group(1).strip()
                            else:
                                # Fallback: just remove "write" prefix and file path parts
                                content_request = command_lower.replace("write", "").strip()
                                if file_path:
                                    import os
                                    filename = os.path.basename(file_path)
                                    content_request = content_request.replace(f"in {filename}", "").strip()
                                    # Remove folder name if present
                                    if "/" in file_path or "\\" in file_path:
                                        folder_name = os.path.dirname(file_path).replace("\\", "/").split("/")[-1]
                                        content_request = content_request.replace(f"in {folder_name}", "").strip()
                        
                        if content_request:
                            logging.info(f"[AGENT] Generating content for: {content_request}")
                            # ask_general is already imported at the top of the file
                            
                            # Determine content type
                            content_type = "content"
                            command_lower_for_type = command.lower()
                            if "poem" in command_lower_for_type:
                                content_type = "poem"
                            elif "quote" in command_lower_for_type:
                                content_type = "quote"
                            elif "story" in command_lower_for_type:
                                content_type = "story"
                            elif "html" in command_lower_for_type or ("code" in command_lower_for_type and "html" in content_request.lower()):
                                content_type = "html"
                            elif "css" in command_lower_for_type:
                                content_type = "css"
                            elif "javascript" in command_lower_for_type or "js" in command_lower_for_type:
                                content_type = "javascript"
                            elif "python" in command_lower_for_type or "py" in command_lower_for_type:
                                content_type = "python"
                            elif "code" in command_lower_for_type:
                                content_type = "code"
                            
                            # Generate content
                            if content_type == "poem":
                                generation_prompt = f"""The user wants to write a poem. Request: {content_request}

Generate ONLY the poem itself. No explanations, no meta-commentary, no introduction text like "Here is a poem:", just the poem text directly.
Make it well-structured with verses/paragraphs, creative, and meaningful (100-300 words)."""
                            elif content_type == "quote":
                                generation_prompt = f"""The user wants to write a quote. Request: {content_request}

Generate ONLY the quote itself. No explanations, no meta-commentary, no introduction text like "Here is a quote:", just the quote text directly.
Make it inspirational, meaningful, and well-written (50-200 words)."""
                            elif content_type == "html":
                                generation_prompt = f"""The user wants to write HTML code. Request: {content_request}

Generate ONLY valid, complete HTML code. No explanations, no meta-commentary, no introduction text like "Here is HTML code:".
Include proper DOCTYPE, html, head, and body tags. Make it a complete, working HTML document.
If the request is for "basic html code", create a simple but complete HTML page with a title, some content, and proper structure."""
                            elif content_type == "css":
                                generation_prompt = f"""The user wants to write CSS code. Request: {content_request}

Generate ONLY valid CSS code. No explanations, no meta-commentary, no introduction text.
Make it well-structured and complete CSS."""
                            elif content_type == "javascript" or content_type == "python" or content_type == "code":
                                generation_prompt = f"""The user wants to write {content_type} code. Request: {content_request}

Generate ONLY valid, complete {content_type} code. No explanations, no meta-commentary, no introduction text.
Make it well-structured, complete, and functional code."""
                            else:
                                generation_prompt = f"""The user wants to write: {content_request}

Generate appropriate content based on what they want to write.
Generate ONLY the content itself. No explanations, no meta-commentary, no introduction text. Just the content to write.
Keep it concise and appropriate (50-200 words for simple requests, 100-300 words for complex topics)."""
                            
                            generated_content = ask_general(generation_prompt)
                            if generated_content and generated_content.strip():
                                content_to_write = generated_content.strip()
                                logging.info(f"[AGENT] Generated {len(content_to_write)} characters of content")
                            else:
                                response = "Failed to generate content"
                                update_history(f"You: {command}\nFriday: {response}")
                                return response
                        else:
                            logging.warning(f"[AGENT] Could not extract content request from command: {command}")
                    
                    # Write to file
                    if content_to_write:
                        write_file(file_path, content_to_write)
                        response = f"Wrote to {file_path}"
                    else:
                        response = f"File {file_path} created/opened (no content to write)"
                    
                    update_history(f"You: {command}\nFriday: {response}")
                    return response
                except Exception as e:
                    logging.error(f"File write error: {e}")
                    response = f"Error writing to file: {str(e)}"
                    update_history(f"You: {command}\nFriday: {response}")
                    return response
            else:
                # No file path, fall through to normal write handler
                pass
        
        # Normal write handler (for input fields)
        try:
            # Use smart_write to handle both direct typing and LLM generation
            result = smart_write(command)
            
            if result["success"]:
                method_msg = "Generated and typed" if result["method"] == "generated" else "Typed"
                response = f"{method_msg} content into input field."
            else:
                response = result.get("message", "Failed to write text")
            
            update_history(f"You: {command}\nFriday: {response}")
            return response
        except Exception as e:
            logging.error(f"Write error: {e}")
            response = f"Could not write text: {str(e)}"
            update_history(f"You: {command}\nFriday: {response}")
            return response

    # ---------- CLICK ELEMENT (VISION-BASED) ----------
    if itype == "click":
        # Check if this is actually a YouTube command that was misclassified
        is_youtube_active = SESSION.get("site") == "youtube" and SESSION.get("app") == "chrome"
        target = intent.get("target", "").lower() if intent.get("target") else ""
        command_lower_for_check = command.lower().strip()
        
        # YouTube command patterns that might be misclassified as click
        youtube_click_patterns = {
            "open_comments": ["comment", "comments"],
            "like": ["like"],
            "dislike": ["dislike"],
            "scroll_comments": ["scroll comment", "scroll comments"],
        }
        
        # If on YouTube and target matches YouTube pattern, convert to YouTube intent
        converted_to_youtube = False
        if is_youtube_active:
            for youtube_action, patterns in youtube_click_patterns.items():
                if any(pattern in target or pattern in command_lower_for_check for pattern in patterns):
                    logging.info(f"[AGENT] Misclassified YouTube command detected, converting 'click' to 'youtube' (action: {youtube_action})")
                    itype = "youtube"
                    intent["type"] = "youtube"
                    intent["action"] = youtube_action
                    # Remove target since it's now a YouTube action
                    if "target" in intent:
                        del intent["target"]
                    converted_to_youtube = True
                    break
        
        # If we converted to YouTube, skip click handler and let YouTube handler process it
        if converted_to_youtube:
            # Fall through to YouTube handler below
            pass
        else:
            # Normal click handling
            try:
                # Extract target description from intent or command
                target = intent.get("target", "")
                
                # If no target in intent, extract from command (remove "click" prefix)
                if not target:
                    command_lower = command.lower().strip()
                    if command_lower.startswith("click"):
                        target = command_lower[5:].strip()
                        for word in ["the", "on", "at", "in"]:
                            if target.startswith(word + " "):
                                target = target[len(word)+1:].strip()
                
                if not target:
                    response = "What would you like me to click?"
                    update_history(f"You: {command}\nFriday: {response}")
                    return response

                # DOM-first when Chrome is active
                if SESSION.get("app") == "chrome":
                    try:
                        from dom_actions import click_text_dom
                        if click_text_dom(target):
                            response = f"Clicked {target}"
                            update_history(f"You: {command}\nFriday: {response}")
                            return response
                    except Exception as e:
                        logging.debug(f"[CLICK] DOM click failed, falling back to vision: {e}")
                
                # Vision fallback
                from vision import QWEN_API_KEY, click_element
                if not QWEN_API_KEY or QWEN_API_KEY.strip() == "" or "YOUR_" in QWEN_API_KEY:
                    response = "Vision model not working properly. Please provide a valid QWEN_API_KEY in your .env file."
                    update_history(f"You: {command}\nFriday: {response}")
                    return response
                
                logging.info(f"[CLICK] Attempting vision click: {target}")
                success = click_element(target)
                
                if success:
                    response = f"Clicked {target}"
                else:
                    response = f"Could not find {target} on screen. If this persists, vision model may not be working properly - please check your QWEN_API_KEY."
                
                update_history(f"You: {command}\nFriday: {response}")
                return response
            except Exception as e:
                logging.error(f"Click error: {e}")
                error_str = str(e).lower()
                if "api key" in error_str or "authentication" in error_str or "401" in error_str or "403" in error_str:
                    response = "Vision model not working properly. Please provide a valid QWEN_API_KEY in your .env file."
                else:
                    response = f"Could not click: {str(e)}"
                update_history(f"You: {command}\nFriday: {response}")
                return response

    # ---------- VISION / SCREEN ANALYSIS ----------
    if itype == "vision" or "analyze screen" in command.lower() or "what's on screen" in command.lower() or "what do you see" in command.lower():
        try:
            # Check if QWEN_API_KEY is set
            from vision import QWEN_API_KEY
            if not QWEN_API_KEY or QWEN_API_KEY.strip() == "" or "YOUR_" in QWEN_API_KEY:
                response = "Vision model not working properly. Please provide a valid QWEN_API_KEY in your .env file."
                update_history(f"You: {command}\nFriday: {response}")
                return response
            
            task = command if "analyze" in command.lower() else "Analyze the screen and suggest safe UI actions if any issues are visible."
            logging.info(f"[VISION] Analyzing screen with task: {task}")
            actions = analyze_screen(task)
            
            if actions and len(actions) > 0:
                logging.info(f"[VISION] Executing {len(actions)} actions")
                execute_actions(actions)
                response = f"Executed {len(actions)} screen actions."
            else:
                response = "Screen analyzed. No actions needed."
            
            update_history(f"You: {command}\nFriday: {response}")
            return response
        except Exception as e:
            logging.error(f"Vision error: {e}")
            # Check if error is related to API key
            error_str = str(e).lower()
            if "api key" in error_str or "authentication" in error_str or "401" in error_str or "403" in error_str or "400" in error_str:
                response = "Vision model not working properly. Please provide a valid GEMINI_API_KEY in your .env file."
            else:
                response = f"Could not analyze screen: {str(e)}"
            update_history(f"You: {command}\nFriday: {response}")
            return response

    # ---------- FALLBACK ----------
    return "I did not understand the command."
