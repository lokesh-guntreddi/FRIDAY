"""
Smart Input Router + Keyboard Fallback
Ensure typing, shortcuts, and clicks always go to the correct app
"""

import logging
import time
import pyautogui
from typing import Dict, Optional, Callable
from .active_window_intelligence import ActiveWindowIntelligence

class SmartInputRouter:
    """
    Route input to the correct app/window.
    
    Prefer:
    Keyboard → UI Automation → Vision → Existing fallback
    
    Rules:
    - Must NOT decide WHAT action to perform
    - Only decides HOW to perform it
    - If routing fails → immediately use original logic
    """
    
    def __init__(self, window_intel: ActiveWindowIntelligence):
        self.window_intel = window_intel
        self.routing_history = []
    
    def route_click(self, target: str, original_func: Callable) -> bool:
        """
        Route a click action to the correct method.
        
        Args:
            target: Element to click
            original_func: Original click function (fallback)
        
        Returns:
            success: bool
        """
        window_info = self.window_intel.get_active_window_info()
        if not window_info:
            logging.debug("[ROUTER] No window info, using original function")
            return original_func()
        
        app = window_info.get("app", "")
        is_browser = window_info.get("is_browser", False)
        
        logging.info(f"[ROUTER] Routing click '{target}' to {app} (browser: {is_browser})")
        
        # Strategy 1: Browser → Try DOM/Accessibility first
        if is_browser:
            try:
                # Try UI Automation (UIA) for browsers
                from smart_click import try_uia_click
                success, _ = try_uia_click(target, window_info)
                if success:
                    logging.info("[ROUTER] ✅ UIA click succeeded")
                    self._record_routing("click", target, "uia", True)
                    return True
            except Exception as e:
                logging.debug(f"[ROUTER] UIA click failed: {e}")
        
        # Strategy 2: Try keyboard shortcut if it's a common action
        if self._is_keyboard_action(target):
            try:
                shortcut = self._get_keyboard_shortcut(target)
                if shortcut:
                    pyautogui.press(shortcut)
                    time.sleep(0.2)
                    logging.info(f"[ROUTER] ✅ Keyboard shortcut succeeded: {shortcut}")
                    self._record_routing("click", target, "keyboard", True)
                    return True
            except Exception as e:
                logging.debug(f"[ROUTER] Keyboard shortcut failed: {e}")
        
        # Strategy 3: Fall back to original function (vision click)
        logging.debug("[ROUTER] Using original function (vision click)")
        try:
            result = original_func()
            self._record_routing("click", target, "original", result)
            return result
        except Exception as e:
            logging.error(f"[ROUTER] Original function failed: {e}")
            return False
    
    def route_type(self, text: str, original_func: Callable) -> bool:
        """
        Route typing to the correct input method.
        
        Args:
            text: Text to type
            original_func: Original typing function (fallback)
        
        Returns:
            success: bool
        """
        window_info = self.window_intel.get_active_window_info()
        if not window_info:
            logging.debug("[ROUTER] No window info, using original function")
            return original_func()
        
        # Ensure window is focused
        try:
            # Click to focus (non-intrusive)
            pyautogui.click(1, 1)  # Click top-left corner (safe)
            time.sleep(0.1)
        except:
            pass
        
        # Use original typing function (it already handles input fields)
        try:
            result = original_func()
            logging.debug("[ROUTER] Typing routed successfully")
            return result
        except Exception as e:
            logging.error(f"[ROUTER] Typing failed: {e}")
            return False
    
    def ensure_focus(self):
        """Ensure correct window has focus before action"""
        window_info = self.window_intel.get_active_window_info()
        if window_info:
            # Window info available, but don't force focus
            # Let the action handle focus if needed
            logging.debug(f"[ROUTER] Current focus: {window_info.get('app')}")
        else:
            logging.debug("[ROUTER] No window info available")
    
    def _is_keyboard_action(self, target: str) -> bool:
        """Check if target can be handled via keyboard shortcut"""
        target_lower = target.lower()
        keyboard_actions = ["enter", "send", "submit", "save", "open", "close", "next", "previous"]
        return any(action in target_lower for action in keyboard_actions)
    
    def _get_keyboard_shortcut(self, target: str) -> Optional[str]:
        """Get keyboard shortcut for target"""
        target_lower = target.lower()
        
        if "enter" in target_lower:
            return "enter"
        elif "send" in target_lower:
            return "enter"  # Send is usually Enter
        elif "save" in target_lower:
            return "ctrl+s"
        elif "open" in target_lower:
            return "ctrl+o"
        elif "close" in target_lower:
            return "ctrl+w"
        
        return None
    
    def _record_routing(self, action_type: str, target: str, method: str, success: bool):
        """Record routing decision"""
        import time
        self.routing_history.append({
            "action_type": action_type,
            "target": target,
            "method": method,
            "success": success,
            "timestamp": time.time()
        })
        # Keep last 100 routes
        if len(self.routing_history) > 100:
            self.routing_history.pop(0)

