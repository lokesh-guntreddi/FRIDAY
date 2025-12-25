"""
ActionAgent - All UI actions go through here
Follows strict order: DOM → Accessibility → Vision → Keyboard
"""

import logging
from typing import Dict, Optional, Tuple
from smart_click import smart_click, get_active_window_info
from vision import execute_actions
import pyautogui
import time

class ActionAgent:
    """
    Handles all UI actions:
    - Clicking (via smart_click)
    - Typing
    - Keyboard shortcuts
    - App launching
    - Window management
    
    All clicks must go through smart_click() which follows:
    DOM → Accessibility → Vision → Verify → Retry
    """
    
    def __init__(self):
        self.action_history = []
    
    def click(self, target: str, context: Dict = None) -> Tuple[bool, str]:
        """
        Click an element using smart_click engine (wraps existing click_element).
        Returns (success, message)
        """
        logging.info(f"[ACTION] Clicking: {target}")
        
        try:
            # Use existing click_element function (via smart_click wrapper)
            from vision import click_element
            success = click_element(target)
            
            if success:
                message = f"Clicked {target}"
                logging.info(f"[ACTION] ✅ {message}")
            else:
                message = f"Could not find or click {target}"
                logging.warning(f"[ACTION] ❌ {message}")
            
            self._record_action("click", target, success)
            return success, message
            
        except Exception as e:
            logging.error(f"[ACTION] Click error: {e}")
            self._record_action("click", target, False)
            return False, f"Click failed: {str(e)}"
    
    def type_text(self, text: str, delay: float = 0.05) -> Tuple[bool, str]:
        """Type text into focused field"""
        try:
            logging.info(f"[ACTION] Typing: {text[:50]}...")
            pyautogui.write(text, interval=delay)
            time.sleep(0.2)
            self._record_action("type", text[:50], True)
            return True, f"Typed text"
        except Exception as e:
            logging.error(f"[ACTION] Type error: {e}")
            self._record_action("type", text[:50], False)
            return False, f"Type failed: {str(e)}"
    
    def press_key(self, key: str) -> Tuple[bool, str]:
        """Press a keyboard key"""
        try:
            logging.info(f"[ACTION] Pressing key: {key}")
            if "+" in key:
                keys = [k.strip() for k in key.split("+")]
                pyautogui.hotkey(*keys)
            else:
                pyautogui.press(key)
            time.sleep(0.2)
            self._record_action("key", key, True)
            return True, f"Pressed {key}"
        except Exception as e:
            logging.error(f"[ACTION] Key press error: {e}")
            self._record_action("key", key, False)
            return False, f"Key press failed: {str(e)}"
    
    def execute_actions(self, actions: list) -> Tuple[bool, str]:
        """Execute a list of UI actions"""
        try:
            logging.info(f"[ACTION] Executing {len(actions)} actions")
            execute_actions(actions)
            self._record_action("execute_actions", f"{len(actions)} actions", True)
            return True, f"Executed {len(actions)} actions"
        except Exception as e:
            logging.error(f"[ACTION] Execute actions error: {e}")
            self._record_action("execute_actions", f"{len(actions)} actions", False)
            return False, f"Execute actions failed: {str(e)}"
    
    def launch_app(self, app_name: str) -> Tuple[bool, str]:
        """Launch an application"""
        try:
            from app_launcher import open_app_via_search
            logging.info(f"[ACTION] Launching app: {app_name}")
            open_app_via_search(app_name)
            time.sleep(1)
            self._record_action("launch_app", app_name, True)
            return True, f"Launched {app_name}"
        except Exception as e:
            logging.error(f"[ACTION] Launch app error: {e}")
            self._record_action("launch_app", app_name, False)
            return False, f"Launch app failed: {str(e)}"
    
    def navigate_browser(self, url_or_query: str) -> Tuple[bool, str]:
        """Navigate browser to URL or search query"""
        try:
            from browser_actions import chrome_search
            logging.info(f"[ACTION] Navigating browser: {url_or_query}")
            chrome_search(url_or_query)
            time.sleep(1)
            self._record_action("navigate", url_or_query, True)
            return True, f"Navigated to {url_or_query}"
        except Exception as e:
            logging.error(f"[ACTION] Navigate error: {e}")
            self._record_action("navigate", url_or_query, False)
            return False, f"Navigate failed: {str(e)}"
    
    def _record_action(self, action_type: str, target: str, success: bool):
        """Record action in history"""
        self.action_history.append({
            "type": action_type,
            "target": target,
            "success": success,
            "timestamp": time.time()
        })
        # Keep last 50 actions
        if len(self.action_history) > 50:
            self.action_history.pop(0)

