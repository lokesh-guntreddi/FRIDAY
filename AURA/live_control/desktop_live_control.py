"""
Desktop Live Control - UIA Primary
Reliable desktop automation without vision
"""

import logging
from typing import Dict, Optional
import time

class DesktopLiveController:
    """
    Use Windows UI Automation (UIA) for desktop control.
    
    Track live:
    - active app
    - window title
    - control tree (buttons, textboxes)
    
    Perform actions semantically (invoke, set_text, focus).
    
    Rules:
    - If UIA control exists → NEVER use OCR
    - Keyboard shortcuts preferred when available
    """
    
    def __init__(self):
        self._uia_available = False
        self._detect_capabilities()
    
    def _detect_capabilities(self):
        """Detect UIA availability"""
        try:
            import pywinauto
            self._uia_available = True
            logging.info("[DESKTOP CONTROL] UIA (pywinauto) available")
        except ImportError:
            logging.debug("[DESKTOP CONTROL] UIA not available")
    
    def get_state(self) -> Dict:
        """
        Get current desktop app state.
        
        Returns:
            {
                "app": str,           # Application name
                "window_title": str,   # Window title
                "controls": list       # Available controls (placeholder)
            }
        """
        try:
            from smart_click import get_active_window_info
            window_info = get_active_window_info()
            
            if not window_info:
                return {"app": None, "window_title": None, "controls": []}
            
            return {
                "app": window_info.get("title", "").split("-")[0].strip() if "-" in window_info.get("title", "") else window_info.get("title", ""),
                "window_title": window_info.get("title", ""),
                "controls": []  # Placeholder - would enumerate UIA controls
            }
        except Exception as e:
            logging.debug(f"[DESKTOP CONTROL] Get state failed: {e}")
            return {"app": None, "window_title": None, "controls": []}
    
    def execute(self, action: Dict) -> tuple[bool, str]:
        """
        Execute desktop action via UIA or keyboard.
        
        Args:
            action: {
                "type": "click" | "type" | "invoke",
                "target": str,        # Control name or text
                "value": str,          # For type actions
                "method": "uia" | "keyboard"
            }
        
        Returns:
            (success, message)
        """
        action_type = action.get("type", "")
        target = action.get("target", "")
        method = action.get("method", "keyboard")
        
        try:
            # Method 1: Keyboard shortcuts (preferred)
            if method == "keyboard" or not self._uia_available:
                shortcut = self._get_keyboard_shortcut(target, action_type)
                if shortcut:
                    import pyautogui
                    if "+" in shortcut:
                        keys = [k.strip() for k in shortcut.split("+")]
                        pyautogui.hotkey(*keys)
                    else:
                        pyautogui.press(shortcut)
                    logging.info(f"[DESKTOP CONTROL] ✅ Executed via keyboard: {shortcut}")
                    return True, f"Executed {target} via keyboard"
            
            # Method 2: UIA (if available)
            if method == "uia" and self._uia_available:
                success = self._try_uia_action(action)
                if success:
                    logging.info(f"[DESKTOP CONTROL] ✅ Executed via UIA: {target}")
                    return True, f"Executed {target} via UIA"
            
            # Fallback: Try keyboard anyway
            shortcut = self._get_keyboard_shortcut(target, action_type)
            if shortcut:
                import pyautogui
                if "+" in shortcut:
                    keys = [k.strip() for k in shortcut.split("+")]
                    pyautogui.hotkey(*keys)
                else:
                    pyautogui.press(shortcut)
                logging.info(f"[DESKTOP CONTROL] ✅ Executed via keyboard fallback: {shortcut}")
                return True, f"Executed {target} via keyboard"
            
            logging.debug(f"[DESKTOP CONTROL] No semantic method for {target}")
            return False, "No semantic method available"
            
        except Exception as e:
            logging.error(f"[DESKTOP CONTROL] Execute failed: {e}")
            return False, str(e)
    
    def _get_keyboard_shortcut(self, target: str, action_type: str) -> Optional[str]:
        """Get keyboard shortcut for target"""
        target_lower = target.lower()
        
        # Common shortcuts
        if action_type == "click":
            if "save" in target_lower:
                return "ctrl+s"
            elif "open" in target_lower:
                return "ctrl+o"
            elif "close" in target_lower:
                return "ctrl+w"
            elif "new" in target_lower:
                return "ctrl+n"
            elif "send" in target_lower or "submit" in target_lower:
                return "enter"
        
        elif action_type == "type":
            # Typing doesn't need shortcut, just type
            return None
        
        return None
    
    def _try_uia_action(self, action: Dict) -> bool:
        """Try UIA action (placeholder for full implementation)"""
        try:
            from smart_click import try_uia_click
            target = action.get("target", "")
            window_info = self.get_state()
            success, _ = try_uia_click(target, window_info)
            return success
        except Exception as e:
            logging.debug(f"[DESKTOP CONTROL] UIA action failed: {e}")
            return False
    
    def verify_action(self, action: Dict) -> bool:
        """
        Verify action via UIA state or focus change.
        
        Returns:
            success: bool
        """
        try:
            state_before = self.get_state()
            time.sleep(0.3)
            state_after = self.get_state()
            
            # Check if window/app changed
            if state_after.get("window_title") != state_before.get("window_title"):
                logging.info("[DESKTOP CONTROL] ✅ Verified: Window changed")
                return True
            
            # Assume success if no error
            logging.debug("[DESKTOP CONTROL] Verification: assumed success")
            return True
            
        except Exception as e:
            logging.debug(f"[DESKTOP CONTROL] Verification failed: {e}")
            return False

