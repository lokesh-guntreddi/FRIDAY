import pyautogui
import time
from session import SESSION

def chrome_search(query: str):
    """Search in Chrome address bar"""
    import logging
    
    # Ensure Chrome is focused before searching
    try:
        from window_focus_utils import ensure_app_focused
        if not ensure_app_focused("chrome", auto_focus=True):
            logging.warning("[BROWSER] Chrome not focused, search may fail")
    except ImportError:
        logging.debug("[BROWSER] window_focus_utils not available, skipping focus check")
    
    logging.info(f"[ACTION] Chrome search: '{query}'")
    print(f"[ACTION] Chrome search: '{query}'")
    
    # DON'T click anywhere - just use keyboard shortcuts
    # Clicking might interfere with Chrome or cause it to close
    
    # Focus address bar directly
    logging.info("[ACTION] Focusing address bar (Ctrl+L)...")
    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.8)  # Increased wait for address bar to be ready
    
    # Clear any existing text (select all and delete)
    logging.info("[ACTION] Clearing address bar...")
    pyautogui.hotkey("ctrl", "a")
    time.sleep(0.1)
    
    # Type query
    logging.info(f"[ACTION] Typing query: '{query}'...")
    pyautogui.write(query, interval=0.05)
    time.sleep(0.3)
    
    # Press Enter to search
    logging.info("[ACTION] Pressing Enter to search...")
    pyautogui.press("enter")
    time.sleep(3)  # Wait for page to load
    
    logging.info(f"[ACTION] Chrome search completed: '{query}'")
    print(f"[ACTION] Chrome search completed: '{query}'")

def search_youtube(query: str):
    """Search within YouTube (assumes already on YouTube)"""
    import logging
    logging.info(f"[ACTION] YouTube search: '{query}'")
    print(f"[ACTION] YouTube search: '{query}'")
    pyautogui.press("/")
    time.sleep(0.3)
    logging.info(f"[ACTION] Typing YouTube query: '{query}'...")
    pyautogui.write(query, interval=0.05)
    logging.info("[ACTION] Pressing Enter to search YouTube...")
    pyautogui.press("enter")
    time.sleep(3)
    logging.info(f"[ACTION] YouTube search completed: '{query}'")
    print(f"[ACTION] YouTube search completed: '{query}'")

def play_first_video():
    """
    Play the first video in YouTube search results
    Uses adaptive method: Tab a few times, then arrow keys to navigate
    (No fixed tab count - varies based on page content)
    """
    try:
        import logging
        
        # Close any menus/overlays
        pyautogui.press("esc")
        time.sleep(0.2)
        pyautogui.press("esc")  # Ensure menu is closed
        time.sleep(0.2)
        
        # Click to focus page
        pyautogui.click(200, 200)
        time.sleep(0.2)
        
        # Tab a few times to get into video area, then use arrow keys
        logging.info("[BROWSER] Navigating to first video (adaptive method)...")
        for _ in range(10):  # Start with reasonable number of tabs
            pyautogui.press("tab")
            time.sleep(0.1)
        
        time.sleep(0.3)
        
        # Use arrow keys for precise navigation, then Enter
        pyautogui.press("enter")
        time.sleep(1.5)
        logging.info("[BROWSER] First video should be playing")
    except Exception as e:
        import logging
        logging.error(f"[BROWSER ERROR] play_first_video: {e}")

def pause_resume():
    """Pause or resume video playback"""
    import logging
    logging.info("[ACTION] Pause/Resume video (Space key)...")
    print("[ACTION] Pause/Resume video (Space key)...")
    pyautogui.press("space")
    time.sleep(0.3)
    logging.info("[ACTION] Pause/Resume: EXECUTED")

def volume_up():
    """Increase system volume"""
    import logging
    logging.info("[ACTION] Increasing system volume...")
    print("[ACTION] Increasing system volume...")
    pyautogui.press("volumeup")
    time.sleep(0.2)
    logging.info("[ACTION] Volume up: EXECUTED")

def volume_down():
    """Decrease system volume"""
    import logging
    logging.info("[ACTION] Decreasing system volume...")
    print("[ACTION] Decreasing system volume...")
    pyautogui.press("volumedown")
    time.sleep(0.2)
    logging.info("[ACTION] Volume down: EXECUTED")

def mute_unmute():
    """Toggle mute/unmute"""
    import logging
    logging.info("[ACTION] Toggling mute/unmute...")
    print("[ACTION] Toggling mute/unmute...")
    pyautogui.press("volumemute")
    time.sleep(0.2)
    logging.info("[ACTION] Mute/Unmute: EXECUTED")

