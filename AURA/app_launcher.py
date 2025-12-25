import pyautogui
import time
import os
import subprocess
import logging

def is_app_installed(app_name: str) -> bool:
    """
    Check if a desktop application is installed on Windows.
    
    Args:
        app_name: Name of the app to check (e.g., "whatsapp", "gmail")
    
    Returns:
        True if app appears to be installed, False otherwise
    """
    try:
        # Common app names mapping (desktop app name -> search name)
        app_mapping = {
            "whatsapp": "whatsapp",
            "gmail": "gmail",
            "outlook": "outlook",
            "teams": "microsoft teams",
            "slack": "slack",
            "discord": "discord"
        }
        
        search_name = app_mapping.get(app_name.lower(), app_name.lower())
        
        # Method 1: Try to find app in Windows Start Menu via registry
        # This is faster than actually trying to open it
        try:
            import winreg
            # Check common registry paths for installed apps
            registry_paths = [
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\App Paths"),
                (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\App Paths"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths"),
            ]
            
            for hkey, path in registry_paths:
                try:
                    key = winreg.OpenKey(hkey, path)
                    # Try to find app in subkeys
                    i = 0
                    while True:
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            if search_name in subkey_name.lower():
                                winreg.CloseKey(key)
                                logging.info(f"[APP_CHECK] Found {app_name} in registry: {subkey_name}")
                                return True
                            i += 1
                        except WindowsError:
                            break
                    winreg.CloseKey(key)
                except Exception:
                    continue
        except ImportError:
            # winreg not available, try alternative method
            pass
        except Exception as e:
            logging.debug(f"[APP_CHECK] Registry check failed: {e}")
        
        # Method 2: Check common installation paths
        common_paths = [
            os.path.expanduser(r"~\AppData\Local\Programs"),
            r"C:\Program Files",
            r"C:\Program Files (x86)",
            os.path.expanduser(r"~\AppData\Roaming\Microsoft\Windows\Start Menu\Programs"),
        ]
        
        for base_path in common_paths:
            if not os.path.exists(base_path):
                continue
            try:
                for root, dirs, files in os.walk(base_path):
                    # Limit depth to avoid slow searches
                    depth = root[len(base_path):].count(os.sep)
                    if depth > 3:
                        dirs[:] = []  # Don't recurse deeper
                        continue
                    
                    # Check if app name appears in directory or file names
                    all_names = dirs + files
                    for name in all_names:
                        if search_name in name.lower():
                            logging.info(f"[APP_CHECK] Found {app_name} in path: {os.path.join(root, name)}")
                            return True
            except (PermissionError, OSError):
                continue
        
        # Method 3: Try Windows search (quick check - just see if it appears)
        # This is a fallback - we'll actually try opening it in the main handler
        logging.debug(f"[APP_CHECK] Could not find {app_name} via registry or file system")
        return False
        
    except Exception as e:
        logging.debug(f"[APP_CHECK] Error checking if {app_name} is installed: {e}")
        return False

def minimize_all():
    pyautogui.hotkey("win", "d")
    time.sleep(0.5)

def open_app_via_search(app_name: str):
    """Open an application via Windows search"""
    import logging
    
    logging.info(f"[APP_LAUNCHER] ===== START: Opening app '{app_name}' =====")
    
    # Check if app window is already open to prevent duplicate launches
    try:
        from smart_click import get_active_window_info
        logging.info(f"[APP_LAUNCHER] Checking if {app_name} is already open...")
        window_info = get_active_window_info()
        if window_info:
            window_title = window_info.get("title", "").lower()
            app_name_lower = app_name.lower()
            
            # Check if the app is already open (by matching app name in window title)
            # Common patterns: "chrome" in "Google Chrome", "notepad" in "Notepad", etc.
            if app_name_lower in window_title or window_title.startswith(app_name_lower):
                logging.info(f"[APP_LAUNCHER] App {app_name} appears to already be open (window: {window_title})")
                # Just focus the existing window instead of launching again
                # Use Alt+Tab or safe click method instead of clicking in title bar area
                # For browser apps, click in address bar; for others, use Alt+Tab
                if app_name_lower == "chrome" or "browser" in app_name_lower:
                    logging.info(f"[APP_LAUNCHER] Focusing browser app via address bar click")
                    screen_width, screen_height = pyautogui.size()
                    pyautogui.click(screen_width // 2, 50)  # Address bar area (safe)
                else:
                    # For non-browser apps, use Alt+Tab to focus without clicking
                    # This avoids accidentally clicking close button on small windows
                    logging.info(f"[APP_LAUNCHER] Focusing non-browser app via Alt+Tab")
                    pyautogui.hotkey("alt", "tab")
                    time.sleep(0.2)
                time.sleep(0.3)
                logging.info(f"[APP_LAUNCHER] ===== END: App {app_name} already open, focused =====")
                return
    except Exception as e:
        logging.info(f"[APP_LAUNCHER] Could not check if app is open: {e}")
        # Continue with launch if check fails
    
    logging.info(f"[APP_LAUNCHER] App {app_name} not found open, launching new instance...")

    # Special handling: prefer CDP-enabled Chrome launch if available
    if app_name.lower() == "chrome":
        try:
            script_path = os.path.join(os.path.dirname(__file__), "start-chrome-cdp.ps1")
            if os.path.exists(script_path):
                logging.info(f"[APP_LAUNCHER] Launching Chrome via CDP script: {script_path}")
                subprocess.Popen([
                    "powershell.exe",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    script_path
                ])
                # Give Chrome a moment to start
                time.sleep(4.0)
                
                # CRITICAL: Actively focus Chrome after launch
                logging.info("[APP_LAUNCHER] Actively focusing Chrome window...")
                from window_manager import focus_app_window, verify_window_focused
                if focus_app_window("chrome", timeout=3.0):
                    logging.info("[APP_LAUNCHER] Chrome window focused successfully")
                    # Verify focus
                    if verify_window_focused("chrome"):
                        logging.info("[APP_LAUNCHER] Verified Chrome is focused")
                    else:
                        logging.warning("[APP_LAUNCHER] Chrome focus verification failed")
                else:
                    logging.warning("[APP_LAUNCHER] Failed to focus Chrome window")
                
                logging.info("[APP_LAUNCHER] Chrome CDP launch complete")
                return
            else:
                logging.info(f"[APP_LAUNCHER] CDP script not found at {script_path}, using normal launch")
        except Exception as e:
            logging.warning(f"[APP_LAUNCHER] CDP launch failed, falling back to normal launch: {e}")
    
    # Press Windows key to open start menu
    logging.info(f"[APP_LAUNCHER] Pressing Windows key to open start menu")
    pyautogui.press("win")
    time.sleep(1.0)  # Wait for start menu to open
    logging.info(f"[APP_LAUNCHER] Start menu opened, waiting 1.0s")
    
    # Type app name
    logging.info(f"[APP_LAUNCHER] Typing app name: '{app_name}'")
    pyautogui.write(app_name, interval=0.1)
    time.sleep(0.8)  # Wait for search results
    logging.info(f"[APP_LAUNCHER] App name typed, waiting 0.8s for search results")
    
    # Press Enter ONCE to launch (only once to prevent duplicate launches)
    logging.info(f"[APP_LAUNCHER] Pressing Enter to launch {app_name}")
    pyautogui.press("enter")
    time.sleep(4.0)  # Increased wait for app to fully launch and be ready
    logging.info(f"[APP_LAUNCHER] Enter pressed, waiting 4.0s for app to launch")
    
    # CRITICAL: Actively focus the app window after launch
    logging.info(f"[APP_LAUNCHER] Actively focusing {app_name} window...")
    try:
        from window_manager import focus_app_window, verify_window_focused
        if focus_app_window(app_name, timeout=3.0):
            logging.info(f"[APP_LAUNCHER] {app_name} window focused successfully")
            # Verify focus
            if verify_window_focused(app_name):
                logging.info(f"[APP_LAUNCHER] Verified {app_name} is focused")
            else:
                logging.warning(f"[APP_LAUNCHER] {app_name} focus verification failed")
        else:
            logging.warning(f"[APP_LAUNCHER] Failed to focus {app_name} window")
    except Exception as e:
        logging.debug(f"[APP_LAUNCHER] Focus attempt failed: {e}")
    
    logging.info(f"[APP_LAUNCHER] ===== END: App launch complete: {app_name} =====")

def maximize_window():
    pyautogui.hotkey("win", "up")
    time.sleep(0.3)
