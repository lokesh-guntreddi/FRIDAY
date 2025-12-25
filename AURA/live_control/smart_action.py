"""
Smart Action - Master Decision Hierarchy
Browser DOM → Desktop UIA → System Events → Vision (fallback only)
"""

import logging
from typing import Dict, Optional, Tuple
from .browser_live_control import BrowserLiveController
from .desktop_live_control import DesktopLiveController
from .system_event_tracker import SystemEventTracker
from .vision_fallback import VisionFallback

class SmartAction:
    """
    Master decision hierarchy for all actions.
    
    Decision order:
    1. Browser DOM / CDP control
    2. OS Accessibility (Windows UI Automation)
    3. System events (focus, files, app lifecycle)
    4. Vision / OCR (ON-DEMAND ONLY)
    """
    
    def __init__(self):
        self.browser_controller = BrowserLiveController()
        self.desktop_controller = DesktopLiveController()
        self.system_tracker = SystemEventTracker()
        self.vision_fallback = VisionFallback()
        
        # Start system tracker
        try:
            self.system_tracker.start()
        except Exception as e:
            logging.debug(f"[SMART ACTION] System tracker start failed: {e}")
    
    def execute(self, action: Dict, context: Dict = None) -> Tuple[bool, str, str]:
        """
        Execute action following master decision hierarchy.
        
        Args:
            action: {
                "type": "click" | "type" | "navigate" | etc.,
                "target": str,
                "value": str,
                ...
            }
            context: Optional context (app, window, etc.)
        
        Returns:
            (success, message, method_used)
        """
        action_type = action.get("type", "")
        target = action.get("target", "")
        
        # Identify environment
        environment = self._identify_environment(context)
        
        logging.info(f"[LIVE CONTROL] Environment: {environment.upper()} | Action: {action_type} | Target: {target}")
        
        # STEP 1: Browser DOM / CDP (if browser)
        if environment == "browser":
            success, message = self.browser_controller.execute(action)
            if success:
                # Verify
                if self.browser_controller.verify_action(action):
                    logging.info(f"[LIVE CONTROL] ✅ Method: Browser DOM | Verification: SUCCESS")
                    return True, message, "browser_dom"
                else:
                    logging.warning(f"[LIVE CONTROL] ⚠️ Method: Browser DOM | Verification: FAILED")
                    # Continue to next method
        
        # STEP 2: Desktop UIA (if desktop app)
        if environment == "desktop":
            success, message = self.desktop_controller.execute(action)
            if success:
                # Verify
                if self.desktop_controller.verify_action(action):
                    logging.info(f"[LIVE CONTROL] ✅ Method: Desktop UIA | Verification: SUCCESS")
                    return True, message, "desktop_uia"
                else:
                    logging.warning(f"[LIVE CONTROL] ⚠️ Method: Desktop UIA | Verification: FAILED")
                    # Continue to next method
        
        # STEP 3: Keyboard shortcuts (universal fallback)
        if action_type == "click":
            shortcut = self._get_keyboard_shortcut(target)
            if shortcut:
                try:
                    import pyautogui
                    if "+" in shortcut:
                        keys = [k.strip() for k in shortcut.split("+")]
                        pyautogui.hotkey(*keys)
                    else:
                        pyautogui.press(shortcut)
                    logging.info(f"[LIVE CONTROL] ✅ Method: Keyboard Shortcut | Key: {shortcut}")
                    return True, f"Executed via keyboard: {shortcut}", "keyboard"
                except Exception as e:
                    logging.debug(f"[LIVE CONTROL] Keyboard shortcut failed: {e}")
        
        # STEP 4: Vision / OCR (STRICT FALLBACK ONLY)
        if self.vision_fallback.should_use_vision(environment, action):
            before_state = self._get_state(environment)
            
            # Locate element
            located = self.vision_fallback.locate(target, context)
            if located:
                try:
                    import pyautogui
                    pyautogui.click(located["x"], located["y"])
                    
                    # Verify
                    after_state = self._get_state(environment)
                    if self.vision_fallback.verify_vision_action(action, before_state, after_state):
                        logging.info(f"[LIVE CONTROL] ✅ Method: Vision OCR | Confidence: {located['confidence']:.2f}")
                        return True, f"Clicked {target} via OCR", "vision"
                    else:
                        logging.warning(f"[LIVE CONTROL] ⚠️ Method: Vision OCR | Verification: FAILED")
                except Exception as e:
                    logging.error(f"[LIVE CONTROL] Vision click failed: {e}")
        
        # All methods failed
        logging.error(f"[LIVE CONTROL] ❌ All methods failed for {action_type}: {target}")
        return False, "All methods failed", "none"
    
    def _identify_environment(self, context: Dict = None) -> str:
        """Identify current environment"""
        try:
            from smart_click import get_active_window_info
            window_info = get_active_window_info()
            
            if window_info and window_info.get("is_browser"):
                return "browser"
            elif window_info:
                return "desktop"
            else:
                return "system"
        except Exception as e:
            logging.debug(f"[SMART ACTION] Environment detection failed: {e}")
            return "desktop"  # Default
    
    def _get_state(self, environment: str) -> Dict:
        """Get current state"""
        if environment == "browser":
            return self.browser_controller.get_state()
        elif environment == "desktop":
            return self.desktop_controller.get_state()
        else:
            return self.system_tracker.get_current_state()
    
    def _get_keyboard_shortcut(self, target: str) -> Optional[str]:
        """Get keyboard shortcut for target"""
        target_lower = target.lower()
        
        shortcuts = {
            "save": "ctrl+s",
            "open": "ctrl+o",
            "close": "ctrl+w",
            "new": "ctrl+n",
            "send": "enter",
            "submit": "enter",
            "enter": "enter",
        }
        
        for key, shortcut in shortcuts.items():
            if key in target_lower:
                return shortcut
        
        return None

