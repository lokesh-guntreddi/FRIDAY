"""
ContextAgent - Tracks application state and context
Enables follow-up commands without repetition (Perplexity-style)
"""

import logging
from typing import Dict, Optional
from session import SESSION

class ContextAgent:
    """
    Tracks and manages application context:
    - Active app
    - Active window
    - Active contact/site
    - Last successful action
    - Context history
    """
    
    def __init__(self):
        self.context = {
            "active_app": None,
            "active_window": None,
            "active_site": None,
            "active_contact": None,
            "last_action": None,
            "last_target": None,
            "last_success": False,
            "history": []
        }
    
    def get_context(self) -> Dict:
        """Get current context snapshot"""
        # Sync with SESSION
        self.context["active_app"] = SESSION.get("app")
        self.context["active_site"] = SESSION.get("site")
        self.context["mode"] = SESSION.get("mode", "hybrid")
        
        return self.context.copy()
    
    def update_app(self, app: str):
        """Update active application"""
        self.context["active_app"] = app
        SESSION["app"] = app
        logging.info(f"[CONTEXT] Active app: {app}")
    
    def update_site(self, site: str):
        """Update active site/context"""
        self.context["active_site"] = site
        SESSION["site"] = site
        logging.info(f"[CONTEXT] Active site: {site}")
    
    def update_window(self, window_title: str):
        """Update active window"""
        self.context["active_window"] = window_title
        logging.info(f"[CONTEXT] Active window: {window_title}")
    
    def update_contact(self, contact: str):
        """Update active contact (e.g., WhatsApp chat)"""
        self.context["active_contact"] = contact
        logging.info(f"[CONTEXT] Active contact: {contact}")
    
    def record_action(self, action: str, target: str, success: bool):
        """Record last action for follow-up commands"""
        self.context["last_action"] = action
        self.context["last_target"] = target
        self.context["last_success"] = success
        
        # Add to history (keep last 10)
        self.context["history"].append({
            "action": action,
            "target": target,
            "success": success
        })
        if len(self.context["history"]) > 10:
            self.context["history"].pop(0)
        
        logging.info(f"[CONTEXT] Recorded action: {action} -> {target} ({'SUCCESS' if success else 'FAILED'})")
    
    def is_youtube_active(self) -> bool:
        """Check if YouTube is currently active"""
        return self.context.get("active_site") == "youtube" and self.context.get("active_app") == "chrome"
    
    def is_whatsapp_active(self) -> bool:
        """Check if WhatsApp is currently active"""
        return self.context.get("active_site") == "whatsapp" and self.context.get("active_app") == "chrome"
    
    def get_last_target(self) -> Optional[str]:
        """Get last clicked/acted target for follow-up commands"""
        return self.context.get("last_target")
    
    def clear_context(self):
        """Clear context (e.g., on app switch)"""
        self.context["active_contact"] = None
        self.context["last_target"] = None
        logging.info("[CONTEXT] Context cleared")

