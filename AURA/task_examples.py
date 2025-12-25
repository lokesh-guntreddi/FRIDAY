"""
Pre-built Task Examples - Ready-to-use automation tasks
Copy and customize these for your needs
"""

import logging
from task_automation import get_automation
from window_manager import safe_maximize_if_needed, focus_app_window
from window_focus_utils import ensure_app_focused

def setup_common_tasks():
    """Setup common automation tasks"""
    automation = get_automation()
    
    # ========== TASK 1: Maximize Chrome when it opens ==========
    def chrome_opened(event_data):
        return event_data.get("app") == "chrome" or "chrome" in str(event_data.get("app", "")).lower()
    
    def maximize_chrome(event_data):
        logging.info("[AUTO TASK] Maximizing Chrome...")
        safe_maximize_if_needed()
        time.sleep(0.5)
    
    automation.register_task(
        "app_open",
        chrome_opened,
        maximize_chrome,
        "Maximize Chrome when it opens"
    )
    
    # ========== TASK 2: Focus Chrome when window changes to Chrome ==========
    def chrome_window_focused(event_data):
        window_title = event_data.get("window_title", "").lower()
        return "chrome" in window_title or "google chrome" in window_title
    
    def ensure_chrome_focused(event_data):
        logging.info("[AUTO TASK] Ensuring Chrome is focused...")
        ensure_app_focused("chrome", auto_focus=True)
    
    automation.register_task(
        "window_focus",
        chrome_window_focused,
        ensure_chrome_focused,
        "Focus Chrome when Chrome window is active"
    )
    
    # ========== TASK 3: Update context when window changes ==========
    def any_window_change(event_data):
        return True  # Always update context
    
    def update_context(event_data):
        from session import SESSION
        window_title = event_data.get("window_title", "")
        app = event_data.get("app", "")
        
        # Update session based on window
        if "chrome" in window_title.lower():
            SESSION["app"] = "chrome"
            if "youtube" in window_title.lower():
                SESSION["site"] = "youtube"
            else:
                SESSION["site"] = None
        elif "notepad" in window_title.lower():
            SESSION["app"] = "notepad"
        
        logging.debug(f"[AUTO TASK] Updated context: app={SESSION.get('app')}, site={SESSION.get('site')}")
    
    automation.register_task(
        "window_focus",
        any_window_change,
        update_context,
        "Update context when window changes"
    )
    
    # ========== TASK 4: Log window changes ==========
    def log_window_changes(event_data):
        window_title = event_data.get("window_title", "Unknown")
        previous = event_data.get("previous", "Unknown")
        logging.info(f"[AUTO TASK] Window changed: {previous} → {window_title}")
    
    automation.register_task(
        "window_focus",
        any_window_change,
        log_window_changes,
        "Log window focus changes"
    )
    
    logging.info("[TASK EXAMPLES] Common tasks registered")

def setup_browser_tasks():
    """Setup browser-specific automation tasks"""
    automation = get_automation()
    
    # ========== TASK: Auto-search when Chrome opens with specific title ==========
    def chrome_with_search_intent(event_data):
        window_title = event_data.get("window_title", "").lower()
        # Check if Chrome opened with a search intent (you can customize this)
        return "chrome" in window_title
    
    def auto_prepare_chrome(event_data):
        logging.info("[AUTO TASK] Preparing Chrome for search...")
        ensure_app_focused("chrome", auto_focus=True)
        time.sleep(0.5)
        # Chrome is now ready for commands
    
    automation.register_task(
        "window_focus",
        chrome_with_search_intent,
        auto_prepare_chrome,
        "Prepare Chrome when it becomes active"
    )

def setup_file_tasks():
    """Setup file-related automation tasks"""
    automation = get_automation()
    
    # ========== TASK: Process downloaded files ==========
    def download_complete(event_data):
        return True  # Process all downloads
    
    def process_download(event_data):
        file_path = event_data.get("file_path", "")
        logging.info(f"[AUTO TASK] Processing download: {file_path}")
        # Add your download processing logic here
        # e.g., move to specific folder, extract, etc.
    
    automation.register_task(
        "download_complete",
        download_complete,
        process_download,
        "Process completed downloads"
    )

def setup_custom_task_example():
    """Example: Create a custom task"""
    automation = get_automation()
    
    # Example: When Notepad opens, type a welcome message
    def notepad_opened(event_data):
        app = event_data.get("app", "").lower()
        return "notepad" in app
    
    def welcome_to_notepad(event_data):
        logging.info("[AUTO TASK] Notepad opened, adding welcome message...")
        import pyautogui
        import time
        
        # Wait for Notepad to be ready
        time.sleep(1.0)
        
        # Type welcome message
        pyautogui.write("Welcome to Notepad! This message was added automatically by FRIDAY.")
    
    automation.register_task(
        "app_open",
        notepad_opened,
        welcome_to_notepad,
        "Add welcome message when Notepad opens"
    )

def setup_command_based_task():
    """Example: Execute FRIDAY commands based on events"""
    automation = get_automation()
    
    # Example: When Chrome opens, automatically search for something
    def chrome_opened_for_search(event_data):
        # You can add conditions here, e.g., check window title for hints
        return event_data.get("app") == "chrome"
    
    def auto_search(event_data):
        logging.info("[AUTO TASK] Chrome opened, performing auto-search...")
        # Use process_command to execute FRIDAY commands
        # process_command("search python tutorial")
        # Note: Be careful with auto-commands to avoid unwanted actions
        pass
    
    automation.register_task(
        "app_open",
        chrome_opened_for_search,
        auto_search,
        "Auto-search when Chrome opens (disabled by default)"
    )

# Initialize all tasks
def initialize_all_tasks():
    """Initialize all pre-built tasks"""
    setup_common_tasks()
    setup_browser_tasks()
    setup_file_tasks()
    # setup_custom_task_example()  # Uncomment to enable
    # setup_command_based_task()  # Uncomment to enable
    
    automation = get_automation()
    automation.start()
    logging.info("[TASK EXAMPLES] All tasks initialized and automation started")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    initialize_all_tasks()
    
    # Keep running
    import time
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        automation = get_automation()
        automation.stop()

