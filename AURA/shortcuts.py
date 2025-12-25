import pyautogui
import time
import logging

# Comprehensive keyboard shortcuts dictionary
SHORTCUTS = {
    # Text editing
    "copy": ["ctrl", "c"],
    "paste": ["ctrl", "v"],
    "cut": ["ctrl", "x"],
    "select_all": ["ctrl", "a"],
    "undo": ["ctrl", "z"],
    "redo": ["ctrl", "y"],
    
    # Window management
    "minimize_all": ["win", "d"],
    "minimize": ["win", "down"],  # Minimize current window
    "maximize": ["win", "up"],  # Maximize current window
    "restore": ["win", "down"],  # Restore/minimize window
    "fullscreen": ["f11"],  # Toggle fullscreen (works in browsers and many apps)
    "exit_fullscreen": ["f11"],  # Exit fullscreen (same as enter, F11 toggles)
    
    # Browser shortcuts
    "address_bar": ["ctrl", "l"],
    "new_tab": ["ctrl", "t"],
    "close_tab": ["ctrl", "w"],
    "reload": ["ctrl", "r"],
    "back": ["alt", "left"],
    "forward": ["alt", "right"],
    
    # Media controls
    "play_pause": ["space"],
    "volume_up": ["volumeup"],
    "volume_down": ["volumedown"],
    "mute": ["volumemute"],
    
    # File operations (application-level)
    "save": ["ctrl", "s"],
    "open": ["ctrl", "o"],
    "new": ["ctrl", "n"],
    
    # Navigation
    "tab": ["tab"],
    "enter": ["enter"],
    "escape": ["esc"],
}

def run_shortcut(name: str, safe: bool = True):
    """
    Execute a keyboard shortcut safely.
    
    Special handling for undo/redo which uses file_ops functions
    for file operation history management.
    
    Args:
        name: Shortcut name from SHORTCUTS dictionary
        safe: If True, enables pyautogui failsafe (move mouse to corner to abort)
    
    Returns:
        bool: True if successful, False otherwise
    """
    if name not in SHORTCUTS:
        logging.warning(f"Shortcut not found: {name}")
        return False
    
    # Special handling for undo/redo - use file_ops functions
    if name == "undo":
        try:
            from file_ops import undo_last
            success = undo_last()
            if success:
                logging.info("[SHORTCUT] Executed undo (file operation)")
            else:
                logging.info("[SHORTCUT] No actions to undo")
            return success
        except Exception as e:
            logging.error(f"[SHORTCUT ERROR] undo: {e}")
            # Fallback to keyboard shortcut
            pass
    
    if name == "redo":
        try:
            from file_ops import redo_last
            success = redo_last()
            if success:
                logging.info("[SHORTCUT] Executed redo (file operation)")
            else:
                logging.info("[SHORTCUT] No actions to redo")
            return success
        except Exception as e:
            logging.error(f"[SHORTCUT ERROR] redo: {e}")
            # Fallback to keyboard shortcut
            pass
    
    keys = SHORTCUTS[name]
    
    try:
        # Enable failsafe for safety
        if safe:
            pyautogui.FAILSAFE = True
        
        # Execute shortcut
        if len(keys) == 1:
            pyautogui.press(keys[0])
        else:
            pyautogui.hotkey(*keys)
        
        # Small delay to allow action to complete
        time.sleep(0.2)
        logging.info(f"[SHORTCUT] Executed: {name} -> {keys}")
        return True
        
    except pyautogui.FailSafeException:
        logging.warning(f"[SHORTCUT] FailSafe triggered - mouse moved to corner")
        return False
    except Exception as e:
        logging.error(f"[SHORTCUT ERROR] {name}: {e}")
        return False

def get_available_shortcuts():
    """Return list of available shortcut names"""
    return list(SHORTCUTS.keys())

def is_shortcut_available(name: str) -> bool:
    """Check if a shortcut exists"""
    return name in SHORTCUTS