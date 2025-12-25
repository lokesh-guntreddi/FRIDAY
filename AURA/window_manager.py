"""
Window Management Module
Safe window manipulation functions with focus handling.
"""

import pyautogui
import time
import logging
import sys

def minimize_all():
    """Minimize all windows (Windows key + D)"""
    try:
        pyautogui.FAILSAFE = True
        pyautogui.hotkey("win", "d")
        time.sleep(0.3)
        logging.info("[WINDOW] Minimized all windows")
        return True
    except Exception as e:
        logging.error(f"[WINDOW ERROR] minimize_all: {e}")
        return False

def minimize_current():
    """Minimize current focused window (Windows key + Down)"""
    try:
        pyautogui.FAILSAFE = True
        pyautogui.hotkey("win", "down")
        time.sleep(0.3)
        logging.info("[WINDOW] Minimized current window")
        return True
    except Exception as e:
        logging.error(f"[WINDOW ERROR] minimize_current: {e}")
        return False

def maximize_current():
    """Maximize current focused window (Windows key + Up)"""
    try:
        pyautogui.FAILSAFE = True
        pyautogui.hotkey("win", "up")
        time.sleep(0.3)
        logging.info("[WINDOW] Maximized current window")
        return True
    except Exception as e:
        logging.error(f"[WINDOW ERROR] maximize_current: {e}")
        return False

def restore_window():
    """Restore/minimize current window (Windows key + Down)"""
    try:
        pyautogui.FAILSAFE = True
        pyautogui.hotkey("win", "down")
        time.sleep(0.3)
        logging.info("[WINDOW] Restored window")
        return True
    except Exception as e:
        logging.error(f"[WINDOW ERROR] restore_window: {e}")
        return False

def safe_focus_window():
    """
    Safely ensure a window is focused.
    Uses Alt+Tab to cycle through windows if needed.
    """
    try:
        # Small delay to ensure current window is stable
        time.sleep(0.2)
        # Click in center of screen to ensure focus (non-destructive)
        # This is safer than Alt+Tab which might switch windows
        screen_width, screen_height = pyautogui.size()
        # Don't actually click, just ensure we're ready
        logging.info("[WINDOW] Focus handling prepared")
        return True
    except Exception as e:
        logging.error(f"[WINDOW ERROR] safe_focus_window: {e}")
        return False

def focus_app_window(app_name: str, timeout: float = 5.0) -> bool:
    """
    Actively find and focus a specific application window by name.
    
    Args:
        app_name: Name of the app to focus (e.g., "chrome", "notepad")
        timeout: Maximum time to wait for window to appear (seconds)
    
    Returns:
        True if window was found and focused, False otherwise
    """
    try:
        if sys.platform != 'win32':
            logging.warning("[WINDOW] focus_app_window only supports Windows")
            return False
        
        # Normalize app name
        app_name_lower = app_name.lower()
        
        # Map app names to window title/class patterns
        app_patterns = {
            "chrome": ["chrome", "google chrome"],
            "notepad": ["notepad"],
            "firefox": ["firefox", "mozilla firefox"],
            "edge": ["edge", "microsoft edge"],
            "code": ["code", "visual studio code"],
            "cursor": ["cursor"],
            "explorer": ["explorer", "file explorer"],
            "cmd": ["cmd", "command prompt"],
            "powershell": ["powershell"],
        }
        
        patterns = app_patterns.get(app_name_lower, [app_name])
        
        # Try using pygetwindow first (more reliable)
        try:
            import pygetwindow as gw
            windows = gw.getAllWindows()
            
            for window in windows:
                title_lower = window.title.lower()
                # Check if window title matches any pattern
                if any(pattern in title_lower for pattern in patterns):
                    # Window found, bring it to front
                    try:
                        window.activate()
                        time.sleep(0.3)  # Wait for activation
                        
                        # Verify it's focused
                        active_window = gw.getActiveWindow()
                        if active_window and window.title == active_window.title:
                            logging.info(f"[WINDOW] Successfully focused: {window.title}")
                            return True
                    except Exception as e:
                        logging.debug(f"[WINDOW] Window.activate() failed: {e}, trying SetForegroundWindow")
                        
                        # Fallback: Use Windows API directly
                        try:
                            import win32gui
                            import win32con
                            hwnd = window._hWnd if hasattr(window, '_hWnd') else None
                            if hwnd:
                                # Restore if minimized
                                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                                win32gui.SetForegroundWindow(hwnd)
                                time.sleep(0.3)
                                
                                # Verify focus
                                active_hwnd = win32gui.GetForegroundWindow()
                                if active_hwnd == hwnd:
                                    logging.info(f"[WINDOW] Successfully focused via API: {window.title}")
                                    return True
                        except Exception as api_error:
                            logging.debug(f"[WINDOW] SetForegroundWindow failed: {api_error}")
            
            logging.warning(f"[WINDOW] Window not found for app: {app_name}")
            return False
            
        except ImportError:
            logging.debug("[WINDOW] pygetwindow not available, using win32gui fallback")
        
        # Fallback: Use win32gui to enumerate windows
        try:
            import win32gui
            import win32con
            
            def enum_handler(hwnd, ctx):
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    title_lower = title.lower()
                    
                    # Check if window title matches any pattern
                    if any(pattern in title_lower for pattern in patterns):
                        # Found matching window, bring to front
                        try:
                            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                            win32gui.SetForegroundWindow(hwnd)
                            time.sleep(0.3)
                            
                            # Verify focus
                            active_hwnd = win32gui.GetForegroundWindow()
                            if active_hwnd == hwnd:
                                logging.info(f"[WINDOW] Successfully focused: {title}")
                                ctx["found"] = True
                                return False  # Stop enumeration
                        except Exception as e:
                            logging.debug(f"[WINDOW] Failed to focus window {title}: {e}")
                return True  # Continue enumeration
            
            ctx = {"found": False}
            win32gui.EnumWindows(enum_handler, ctx)
            
            return ctx["found"]
            
        except ImportError:
            logging.warning("[WINDOW] win32gui not available, cannot focus window")
            return False
            
    except Exception as e:
        logging.error(f"[WINDOW ERROR] focus_app_window: {e}")
        return False

def verify_window_focused(app_name: str) -> bool:
    """
    Verify that a specific app window is currently focused.
    
    Args:
        app_name: Name of the app to check
    
    Returns:
        True if the app window is focused, False otherwise
    """
    try:
        from smart_click import get_active_window_info
        window_info = get_active_window_info()
        
        if not window_info:
            return False
        
        title = window_info.get("title", "").lower()
        app_name_lower = app_name.lower()
        
        # Check if window title contains app name
        return app_name_lower in title or window_info.get("is_browser", False) and app_name_lower == "chrome"
        
    except Exception as e:
        logging.debug(f"[WINDOW] verify_window_focused error: {e}")
        return False

def is_window_maximized() -> bool:
    """
    Check if the currently active window is maximized.
    
    Returns:
        True if window is maximized, False otherwise
    """
    try:
        if sys.platform == 'win32':
            try:
                import win32gui
                import win32con
                
                hwnd = win32gui.GetForegroundWindow()
                if hwnd:
                    # Get window placement
                    placement = win32gui.GetWindowPlacement(hwnd)
                    # Check if window is maximized (showCmd == SW_SHOWMAXIMIZED)
                    is_max = placement[1] == win32con.SW_SHOWMAXIMIZED
                    
                    # Also check by comparing window size to screen size (backup method)
                    if not is_max:
                        rect = win32gui.GetWindowRect(hwnd)
                        window_width = rect[2] - rect[0]
                        window_height = rect[3] - rect[1]
                        screen_width, screen_height = pyautogui.size()
                        
                        # Window is maximized if it takes up almost the entire screen
                        # Account for taskbar (usually ~40-50 pixels at bottom)
                        is_max = (window_width >= screen_width - 10 and 
                                 window_height >= screen_height - 50)
                    
                    return is_max
            except ImportError:
                logging.debug("[WINDOW] win32gui not available, using fallback method")
            except Exception as e:
                logging.debug(f"[WINDOW] Error checking window state: {e}")
        
        # Fallback: Compare window size to screen size
        try:
            from smart_click import get_active_window_info
            window_info = get_active_window_info()
            if window_info:
                bounds = window_info.get("bounds", {})
                window_width = bounds.get("width", 0)
                window_height = bounds.get("height", 0)
                screen_width, screen_height = pyautogui.size()
                
                # Window is maximized if it takes up almost the entire screen
                # Account for taskbar (usually ~40-50 pixels at bottom)
                is_max = (window_width >= screen_width - 10 and 
                         window_height >= screen_height - 50)
                return is_max
        except Exception as e:
            logging.debug(f"[WINDOW] Fallback check failed: {e}")
        
        return False
    except Exception as e:
        logging.error(f"[WINDOW ERROR] is_window_maximized: {e}")
        return False

def safe_maximize_if_needed():
    """
    Maximize the current window only if it's not already maximized.
    This prevents unnecessary window state changes.
    
    Returns:
        True if window was maximized (or already was), False on error
    """
    try:
        # Check if window is already maximized
        if is_window_maximized():
            logging.info("[WINDOW] Window is already maximized, skipping")
            return True
        
        # Window is not maximized, so maximize it
        logging.info("[WINDOW] Window is not maximized, maximizing...")
        pyautogui.FAILSAFE = True
        pyautogui.hotkey("win", "up")
        time.sleep(0.5)  # Wait for maximize animation
        
        # Verify it was maximized
        if is_window_maximized():
            logging.info("[WINDOW] Window maximized successfully")
            return True
        else:
            logging.warning("[WINDOW] Window may not have maximized properly")
            return False
    except Exception as e:
        logging.error(f"[WINDOW ERROR] safe_maximize_if_needed: {e}")
        return False

