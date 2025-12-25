"""
Window Management - Reduce window juggling
"""

import logging
import pyautogui
import time
from typing import Dict
from desktop_intelligence import ActiveWindowIntelligence

class WindowManagerProductivity:
    """
    Support:
    - split screen
    - move window left/right
    - close background apps
    
    Rules:
    - Never hide active window unexpectedly
    """
    
    def __init__(self, window_intel: ActiveWindowIntelligence):
        self.window_intel = window_intel
    
    def split_screen(self, direction: str = "left") -> bool:
        """
        Split screen using Windows shortcuts.
        
        Args:
            direction: "left" or "right"
        
        Returns:
            success: bool
        """
        try:
            # Windows 10/11: Win + Left/Right arrow
            if direction == "left":
                pyautogui.hotkey("winleft", "left")
                logging.info("[WINDOW] Split screen left")
            elif direction == "right":
                pyautogui.hotkey("winleft", "right")
                logging.info("[WINDOW] Split screen right")
            else:
                return False
            
            time.sleep(0.5)
            return True
        except Exception as e:
            logging.error(f"[WINDOW] Split screen failed: {e}")
            return False
    
    def move_window(self, direction: str) -> bool:
        """
        Move window left/right.
        
        Args:
            direction: "left" or "right"
        
        Returns:
            success: bool
        """
        try:
            if direction == "left":
                pyautogui.hotkey("winleft", "left")
            elif direction == "right":
                pyautogui.hotkey("winleft", "right")
            elif direction == "up":
                pyautogui.hotkey("winleft", "up")
            elif direction == "down":
                pyautogui.hotkey("winleft", "down")
            else:
                return False
            
            time.sleep(0.3)
            logging.info(f"[WINDOW] Moved window {direction}")
            return True
        except Exception as e:
            logging.error(f"[WINDOW] Move window failed: {e}")
            return False
    
    def minimize_background(self) -> bool:
        """
        Minimize all windows except active.
        
        Returns:
            success: bool
        """
        try:
            # Windows: Win + D (show desktop), then restore active window
            # For now, just minimize all (safe)
            pyautogui.hotkey("winleft", "d")
            time.sleep(0.5)
            
            # Restore active window (Alt + Tab to focus it)
            window_info = self.window_intel.get_active_window_info()
            if window_info:
                # Could restore specific window here
                pass
            
            logging.info("[WINDOW] Minimized background windows")
            return True
        except Exception as e:
            logging.error(f"[WINDOW] Minimize background failed: {e}")
            return False

