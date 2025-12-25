"""
Window Focus Utilities - Practical helpers using window focus tracking
Use these functions to leverage window focus detection for various tasks
"""

import logging
import time
from typing import Optional, Callable, Dict
from smart_click import get_active_window_info
from window_manager import focus_app_window, verify_window_focused

def wait_for_window_focus(app_name: str, timeout: float = 5.0) -> bool:
    """
    Wait for a specific app window to become focused.
    
    Args:
        app_name: Name of app to wait for (e.g., "chrome", "notepad")
        timeout: Maximum time to wait (seconds)
    
    Returns:
        True if window is focused, False if timeout
    
    Example:
        if wait_for_window_focus("chrome"):
            # Chrome is now focused, safe to perform actions
            chrome_search("github")
    """
    start_time = time.time()
    while time.time() - start_time < timeout:
        if verify_window_focused(app_name):
            logging.info(f"[FOCUS UTILS] {app_name} is now focused")
            return True
        time.sleep(0.2)  # Check every 200ms
    
    logging.warning(f"[FOCUS UTILS] Timeout waiting for {app_name} to focus")
    return False

def ensure_app_focused(app_name: str, auto_focus: bool = True) -> bool:
    """
    Ensure a specific app is focused, focusing it if needed.
    
    Args:
        app_name: Name of app to ensure is focused
        auto_focus: If True, automatically focus the app if not focused
    
    Returns:
        True if app is focused (or was focused), False otherwise
    
    Example:
        if ensure_app_focused("chrome"):
            # Chrome is guaranteed to be focused
            chrome_search("python tutorial")
    """
    if verify_window_focused(app_name):
        logging.debug(f"[FOCUS UTILS] {app_name} is already focused")
        return True
    
    if auto_focus:
        logging.info(f"[FOCUS UTILS] {app_name} not focused, focusing now...")
        if focus_app_window(app_name, timeout=3.0):
            time.sleep(0.3)  # Give window time to fully focus
            if verify_window_focused(app_name):
                logging.info(f"[FOCUS UTILS] Successfully focused {app_name}")
                return True
            else:
                logging.warning(f"[FOCUS UTILS] Focused {app_name} but verification failed")
                return False
        else:
            logging.error(f"[FOCUS UTILS] Failed to focus {app_name}")
            return False
    
    return False

def get_current_window_info() -> Optional[Dict]:
    """
    Get detailed information about the currently focused window.
    
    Returns:
        Dict with window info or None
    
    Example:
        window = get_current_window_info()
        if window and "chrome" in window.get("title", "").lower():
            print("Chrome is active!")
    """
    return get_active_window_info()

def is_app_active(app_name: str) -> bool:
    """
    Check if a specific app is currently active/focused.
    
    Args:
        app_name: Name of app to check
    
    Returns:
        True if app is active, False otherwise
    
    Example:
        if is_app_active("chrome"):
            # Perform Chrome-specific actions
    """
    return verify_window_focused(app_name)

def execute_with_focus(app_name: str, action: Callable, *args, **kwargs):
    """
    Execute an action only if the specified app is focused.
    Will attempt to focus the app if not focused.
    
    Args:
        app_name: Name of app that must be focused
        action: Function to execute
        *args, **kwargs: Arguments to pass to action
    
    Returns:
        Result of action if executed, None if app couldn't be focused
    
    Example:
        def search_github():
            chrome_search("github")
        
        execute_with_focus("chrome", search_github)
    """
    if not ensure_app_focused(app_name, auto_focus=True):
        logging.error(f"[FOCUS UTILS] Cannot execute action: {app_name} not focused")
        return None
    
    try:
        logging.info(f"[FOCUS UTILS] Executing action with {app_name} focused")
        return action(*args, **kwargs)
    except Exception as e:
        logging.error(f"[FOCUS UTILS] Action execution failed: {e}")
        return None

def monitor_window_changes(callback: Callable[[str, str], None], interval: float = 1.0):
    """
    Monitor window focus changes and call callback when window changes.
    
    Args:
        callback: Function(window_title, app_name) called on window change
        interval: How often to check (seconds)
    
    Example:
        def on_window_change(window_title, app_name):
            print(f"Switched to {window_title} ({app_name})")
        
        monitor_window_changes(on_window_change)
    """
    last_window = None
    
    while True:
        try:
            window_info = get_active_window_info()
            if window_info:
                current_window = window_info.get("title", "")
                current_app = window_info.get("browser_type") or "unknown"
                
                if current_window != last_window:
                    callback(current_window, current_app)
                    last_window = current_window
            
            time.sleep(interval)
        except KeyboardInterrupt:
            break
        except Exception as e:
            logging.debug(f"[FOCUS UTILS] Monitor error: {e}")
            time.sleep(interval)

def wait_for_window_change(from_window: Optional[str] = None, timeout: float = 10.0) -> Optional[str]:
    """
    Wait for the window to change from a specific window (or any change).
    
    Args:
        from_window: Window title to wait to change from (None = any change)
        timeout: Maximum time to wait (seconds)
    
    Returns:
        New window title if changed, None if timeout
    
    Example:
        # Wait for user to switch from Chrome
        new_window = wait_for_window_change("Google Chrome", timeout=5.0)
        if new_window:
            print(f"User switched to {new_window}")
    """
    start_time = time.time()
    window_info = get_active_window_info()
    initial_window = window_info.get("title", "") if window_info else ""
    
    if from_window and initial_window != from_window:
        logging.warning(f"[FOCUS UTILS] Current window ({initial_window}) != from_window ({from_window})")
        return initial_window
    
    while time.time() - start_time < timeout:
        window_info = get_active_window_info()
        if window_info:
            current_window = window_info.get("title", "")
            if current_window != initial_window:
                logging.info(f"[FOCUS UTILS] Window changed: {initial_window} → {current_window}")
                return current_window
        time.sleep(0.2)
    
    return None

def get_window_title() -> Optional[str]:
    """
    Get the title of the currently focused window.
    
    Returns:
        Window title or None
    
    Example:
        title = get_window_title()
        if "chrome" in title.lower():
            print("Chrome is active")
    """
    window_info = get_active_window_info()
    return window_info.get("title") if window_info else None

def is_browser_active() -> bool:
    """
    Check if any browser is currently active.
    
    Returns:
        True if a browser window is focused
    
    Example:
        if is_browser_active():
            # Perform browser-specific actions
    """
    window_info = get_active_window_info()
    return window_info.get("is_browser", False) if window_info else False

def get_active_browser_type() -> Optional[str]:
    """
    Get the type of browser currently active (chrome, edge, firefox, etc.).
    
    Returns:
        Browser type or None if no browser is active
    
    Example:
        browser = get_active_browser_type()
        if browser == "chrome":
            # Chrome-specific code
    """
    window_info = get_active_window_info()
    return window_info.get("browser_type") if window_info else None

