"""
Practical Examples: Using Window Focus Tracking
These examples show how to use window focus tracking in real scenarios
"""

import logging
import time

# Example 1: Safe Browser Search with Focus Verification
def example_safe_browser_search():
    """Example: Search in Chrome with focus verification"""
    from window_focus_utils import ensure_app_focused, wait_for_window_focus
    from browser_actions import chrome_search
    from app_launcher import open_app_via_search
    
    # Open Chrome
    open_app_via_search("chrome")
    
    # Wait for Chrome to be focused
    if wait_for_window_focus("chrome", timeout=5.0):
        # Now safe to search
        chrome_search("github")
    else:
        logging.error("Chrome didn't focus in time")

# Example 2: Context-Aware Command Execution
def example_context_aware_action():
    """Example: Execute actions based on current window"""
    from window_focus_utils import get_current_window_info, is_app_active
    
    window_info = get_current_window_info()
    
    if window_info:
        window_title = window_info.get("title", "").lower()
        is_browser = window_info.get("is_browser", False)
        
        if is_browser:
            browser_type = window_info.get("browser_type", "unknown")
            logging.info(f"Browser active: {browser_type}")
            
            if browser_type == "chrome":
                # Chrome-specific actions
                from browser_actions import chrome_search
                chrome_search("python tutorial")
        elif "notepad" in window_title:
            # Notepad-specific actions
            logging.info("Notepad is active - ready for text editing")
        elif "code" in window_title or "cursor" in window_title:
            # Code editor actions
            logging.info("Code editor is active - ready for coding commands")

# Example 3: Monitor Window Changes
def example_monitor_changes():
    """Example: React to window focus changes"""
    from window_focus_utils import monitor_window_changes
    
    def on_window_change(window_title, app_name):
        logging.info(f"Window changed to: {window_title} ({app_name})")
        
        # React to specific windows
        if "chrome" in window_title.lower():
            logging.info("Chrome is now active - browser commands available")
        elif "notepad" in window_title.lower():
            logging.info("Notepad is active - text editing available")
    
    # Start monitoring (this runs in a separate thread)
    monitor_window_changes(on_window_change, interval=1.0)

# Example 4: Execute with Focus Guarantee
def example_execute_with_focus():
    """Example: Execute action only when app is focused"""
    from window_focus_utils import execute_with_focus
    from browser_actions import chrome_search
    
    def search_action():
        chrome_search("github")
    
    # This will ensure Chrome is focused before executing
    execute_with_focus("chrome", search_action)

# Example 5: Wait for User to Switch Windows
def example_wait_for_switch():
    """Example: Wait for user to manually switch windows"""
    from window_focus_utils import wait_for_window_change, get_window_title
    
    current_window = get_window_title()
    logging.info(f"Current window: {current_window}")
    logging.info("Please switch to Chrome...")
    
    new_window = wait_for_window_change(from_window=current_window, timeout=10.0)
    
    if new_window:
        logging.info(f"User switched to: {new_window}")
        if "chrome" in new_window.lower():
            logging.info("Chrome is now active!")
    else:
        logging.warning("User didn't switch windows in time")

# Example 6: Smart App Launch with Focus Verification
def example_smart_app_launch(app_name: str):
    """Example: Launch app and verify it's focused"""
    from window_focus_utils import wait_for_window_focus, verify_window_focused
    from app_launcher import open_app_via_search
    
    # Launch app
    open_app_via_search(app_name)
    
    # Wait for app to focus
    if wait_for_window_focus(app_name, timeout=5.0):
        # Verify it's actually focused
        if verify_window_focused(app_name):
            logging.info(f"{app_name} is open and focused!")
            return True
    
    logging.error(f"Failed to open/focus {app_name}")
    return False

# Example 7: Browser Type Detection
def example_browser_detection():
    """Example: Detect which browser is active"""
    from window_focus_utils import is_browser_active, get_active_browser_type
    
    if is_browser_active():
        browser_type = get_active_browser_type()
        
        if browser_type == "chrome":
            logging.info("Chrome is active - use Chrome-specific functions")
        elif browser_type == "edge":
            logging.info("Edge is active - use Edge-specific functions")
        elif browser_type == "firefox":
            logging.info("Firefox is active - use Firefox-specific functions")
    else:
        logging.info("No browser is currently active")

# Example 8: Focus with Retry Logic
def example_focus_with_retry(app_name: str, max_retries: int = 3):
    """Example: Focus app with retry logic"""
    from window_focus_utils import focus_app_window, verify_window_focused
    
    for attempt in range(max_retries):
        logging.info(f"Focus attempt {attempt + 1}/{max_retries} for {app_name}")
        
        if focus_app_window(app_name, timeout=2.0):
            time.sleep(0.5)  # Give window time to fully focus
            
            if verify_window_focused(app_name):
                logging.info(f"Successfully focused {app_name}")
                return True
        
        if attempt < max_retries - 1:
            logging.warning(f"Focus attempt {attempt + 1} failed, retrying...")
            time.sleep(1.0)
    
    logging.error(f"Failed to focus {app_name} after {max_retries} attempts")
    return False

# Example 9: Conditional Action Based on Focus
def example_conditional_action():
    """Example: Perform different actions based on what's focused"""
    from window_focus_utils import is_app_active, get_current_window_info
    
    if is_app_active("chrome"):
        # Chrome is active
        from browser_actions import chrome_search
        chrome_search("python tutorial")
    elif is_app_active("notepad"):
        # Notepad is active
        import pyautogui
        pyautogui.write("Hello from FRIDAY!")
    else:
        # Check what's actually active
        window_info = get_current_window_info()
        if window_info:
            window_title = window_info.get("title", "Unknown")
            logging.info(f"Unknown app active: {window_title}")

# Example 10: Integration with Existing Commands
def example_integration_with_commands():
    """Example: Integrate focus tracking into existing command flow"""
    from window_focus_utils import ensure_app_focused
    from browser_actions import chrome_search
    
    def safe_chrome_search(query: str) -> bool:
        """Wrapper that ensures Chrome is focused before searching"""
        if ensure_app_focused("chrome", auto_focus=True):
            chrome_search(query)
            return True
        return False
    
    # Use the safe wrapper
    safe_chrome_search("github")

if __name__ == "__main__":
    # Run examples
    logging.basicConfig(level=logging.INFO)
    
    print("Example 1: Safe Browser Search")
    example_safe_browser_search()
    
    print("\nExample 2: Context-Aware Action")
    example_context_aware_action()
    
    print("\nExample 7: Browser Detection")
    example_browser_detection()

