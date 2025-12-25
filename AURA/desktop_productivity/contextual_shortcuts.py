"""
Contextual Shortcuts - Users don't remember shortcuts
"""

import logging
from typing import Dict, Optional
from desktop_intelligence import ActiveWindowIntelligence

class ContextualShortcuts:
    """
    Map common intents (save, close, new tab) to shortcuts based on active app.
    
    Rules:
    - Never override explicit user shortcuts
    - Safe defaults only
    """
    
    def __init__(self, window_intel: ActiveWindowIntelligence):
        self.window_intel = window_intel
        
        # Common shortcuts (mostly universal)
        self.common_shortcuts = {
            "save": "ctrl+s",
            "close": "ctrl+w",
            "new tab": "ctrl+t",
            "new": "ctrl+n",
            "open": "ctrl+o",
            "copy": "ctrl+c",
            "paste": "ctrl+v",
            "cut": "ctrl+x",
            "undo": "ctrl+z",
            "redo": "ctrl+y",
            "find": "ctrl+f",
            "select all": "ctrl+a",
            "print": "ctrl+p",
        }
    
    def get_shortcut(self, intent: str) -> Optional[str]:
        """
        Get keyboard shortcut for intent based on active app.
        
        Args:
            intent: Action intent (e.g., "save", "close", "new tab")
        
        Returns:
            Keyboard shortcut string or None
        """
        intent_lower = intent.lower()
        
        # Check common shortcuts first
        if intent_lower in self.common_shortcuts:
            shortcut = self.common_shortcuts[intent_lower]
            logging.info(f"[SHORTCUT] Mapped '{intent}' → {shortcut}")
            return shortcut
        
        # App-specific shortcuts (could be extended)
        window_info = self.window_intel.get_active_window_info()
        if window_info:
            app = window_info.get("app", "").lower()
            
            # Browser-specific
            if app in ["chrome", "firefox", "edge"]:
                if intent_lower == "close tab":
                    return "ctrl+w"
                elif intent_lower == "new tab":
                    return "ctrl+t"
                elif intent_lower == "reload":
                    return "ctrl+r"
        
        logging.debug(f"[SHORTCUT] No shortcut found for: {intent}")
        return None
    
    def execute_shortcut(self, intent: str) -> bool:
        """
        Execute shortcut for intent.
        
        Returns:
            success: bool
        """
        shortcut = self.get_shortcut(intent)
        if not shortcut:
            return False
        
        try:
            import pyautogui
            if "+" in shortcut:
                keys = [k.strip() for k in shortcut.split("+")]
                pyautogui.hotkey(*keys)
            else:
                pyautogui.press(shortcut)
            
            logging.info(f"[SHORTCUT] Executed: {shortcut}")
            return True
        except Exception as e:
            logging.error(f"[SHORTCUT] Execution failed: {e}")
            return False

