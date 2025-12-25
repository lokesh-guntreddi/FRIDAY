"""
Global Context Memory - Tracks user activity across ALL apps
Read-only for existing commands, write-only for feature modules
"""

import logging
import time
from typing import Dict, Optional
from session import SESSION
from smart_click import get_active_window_info

class GlobalContextMemory:
    """
    Tracks what the user is currently doing across ALL apps.
    
    Rules:
    - Existing commands may READ context
    - Only feature modules may WRITE context
    - Context auto-updates via window focus changes
    """
    
    def __init__(self):
        self.context = {
            "active_app": None,
            "active_window": None,
            "active_tab": None,
            "active_contact": None,
            "active_mode": None,  # watching, typing, browsing, etc.
            "last_action": None,
            "last_target": None,
            "context_history": []
        }
        self._last_window_check = 0
        self._check_interval = 2.0  # Check window every 2 seconds
    
    def get_context(self) -> Dict:
        """Get current context snapshot (READ-ONLY for existing commands)"""
        # Sync with SESSION (backward compatibility)
        self.context["active_app"] = SESSION.get("app")
        self.context["active_site"] = SESSION.get("site")
        
        # Auto-update window if needed (background monitoring)
        current_time = time.time()
        if current_time - self._last_window_check > self._check_interval:
            self._auto_update_window()
            self._last_window_check = current_time
        
        return self.context.copy()
    
    def update_app(self, app: str):
        """Update active application (WRITE - feature modules only)"""
        old_app = self.context.get("active_app")
        self.context["active_app"] = app
        SESSION["app"] = app
        
        if old_app != app:
            logging.info(f"[CONTEXT] App changed: {old_app} → {app}")
            self._add_to_history("app_change", {"from": old_app, "to": app})
    
    def update_site(self, site: str):
        """Update active site/context (WRITE - feature modules only)"""
        old_site = self.context.get("active_site")
        self.context["active_site"] = site
        SESSION["site"] = site
        
        if old_site != site:
            logging.info(f"[CONTEXT] Site changed: {old_site} → {site}")
            self._add_to_history("site_change", {"from": old_site, "to": site})
    
    def update_window(self, window_title: str):
        """Update active window (WRITE - feature modules only)"""
        old_window = self.context.get("active_window")
        self.context["active_window"] = window_title
        
        if old_window != window_title:
            logging.debug(f"[CONTEXT] Window changed: {old_window} → {window_title}")
    
    def update_contact(self, contact: str):
        """Update active contact (e.g., WhatsApp chat) (WRITE - feature modules only)"""
        self.context["active_contact"] = contact
        logging.info(f"[CONTEXT] Active contact: {contact}")
    
    def update_mode(self, mode: str):
        """Update active mode (watching, typing, browsing) (WRITE - feature modules only)"""
        self.context["active_mode"] = mode
        logging.debug(f"[CONTEXT] Active mode: {mode}")
    
    def record_action(self, action: str, target: str, success: bool):
        """Record last action (WRITE - feature modules only)"""
        self.context["last_action"] = action
        self.context["last_target"] = target
        self._add_to_history("action", {"action": action, "target": target, "success": success})
    
    def _auto_update_window(self):
        """Auto-update window from system (background monitoring)"""
        try:
            window_info = get_active_window_info()
            if window_info:
                window_title = window_info.get("title", "")
                if window_title and window_title != self.context.get("active_window"):
                    self.update_window(window_title)
        except Exception as e:
            logging.debug(f"[CONTEXT] Auto-update window failed: {e}")
    
    def _add_to_history(self, event_type: str, data: Dict):
        """Add event to context history"""
        self.context["context_history"].append({
            "type": event_type,
            "data": data,
            "timestamp": time.time()
        })
        # Keep last 50 events
        if len(self.context["context_history"]) > 50:
            self.context["context_history"].pop(0)
    
    def is_youtube_active(self) -> bool:
        """Check if YouTube is currently active (READ-ONLY)"""
        return (self.context.get("active_site") == "youtube" and 
                self.context.get("active_app") == "chrome")
    
    def is_whatsapp_active(self) -> bool:
        """Check if WhatsApp is currently active (READ-ONLY)"""
        return (self.context.get("active_site") == "whatsapp" and 
                self.context.get("active_app") == "chrome")
    
    def get_last_target(self) -> Optional[str]:
        """Get last clicked/acted target for follow-up commands (READ-ONLY)"""
        return self.context.get("last_target")

