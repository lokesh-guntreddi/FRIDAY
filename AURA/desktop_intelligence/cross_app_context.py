"""
Cross-App Context Memory
Enable natural follow-ups like "open it", "save it", "send it"
"""

import logging
import time
from typing import Dict, Optional
from .active_window_intelligence import ActiveWindowIntelligence

class CrossAppContextMemory:
    """
    Store context across apps for natural follow-ups.
    
    Store:
    - last_active_app
    - last_active_window
    - last_active_file
    - last_active_contact
    - last_action
    
    Rules:
    - Context is OPTIONAL
    - Context must never override explicit user commands
    - Context expires safely
    - If context conflicts → ignore context
    """
    
    def __init__(self, window_intel: ActiveWindowIntelligence):
        self.window_intel = window_intel
        self.context = {
            "last_active_app": None,
            "last_active_window": None,
            "last_active_file": None,
            "last_active_contact": None,
            "last_action": None,
            "last_target": None,
            "context_timestamp": 0
        }
        self.context_ttl = 300.0  # Context expires after 5 minutes
    
    def update_context(self, action_type: str, target: str = None, 
                      file_path: str = None, contact: str = None):
        """Update context after an action"""
        window_info = self.window_intel.get_active_window_info()
        
        if window_info:
            self.context["last_active_app"] = window_info.get("app")
            self.context["last_active_window"] = window_info.get("window_title")
        
        if file_path:
            self.context["last_active_file"] = file_path
        
        if contact:
            self.context["last_active_contact"] = contact
        
        if target:
            self.context["last_target"] = target
        
        self.context["last_action"] = action_type
        self.context["context_timestamp"] = time.time()
        
        logging.debug(f"[CONTEXT] Updated: app={self.context['last_active_app']}, action={action_type}")
    
    def get_context(self) -> Dict:
        """Get current context (check expiration)"""
        current_time = time.time()
        age = current_time - self.context.get("context_timestamp", 0)
        
        if age > self.context_ttl:
            logging.debug(f"[CONTEXT] Context expired (age: {age:.1f}s)")
            return {}  # Return empty context if expired
        
        return self.context.copy()
    
    def resolve_follow_up(self, command: str) -> Optional[Dict]:
        """
        Resolve follow-up commands like "open it", "send it", "click it".
        
        Returns:
            Resolved context dict or None if can't resolve
        """
        command_lower = command.lower()
        context = self.get_context()
        
        if not context:
            return None
        
        # Check for follow-up patterns
        follow_up_patterns = {
            "it": context.get("last_target"),
            "that": context.get("last_target"),
            "him": context.get("last_active_contact"),
            "her": context.get("last_active_contact"),
            "the file": context.get("last_active_file"),
            "the app": context.get("last_active_app"),
            "the window": context.get("last_active_window")
        }
        
        for pattern, value in follow_up_patterns.items():
            if pattern in command_lower and value:
                logging.info(f"[CONTEXT] Resolved '{pattern}' → '{value}'")
                return {"target": value, "resolved_from": pattern}
        
        return None
    
    def should_use_context(self, command: str) -> bool:
        """
        Check if command should use context (doesn't conflict with explicit command).
        
        Returns:
            True if context can be safely used
        """
        command_lower = command.lower()
        
        # If command is explicit (has specific target), don't use context
        explicit_patterns = [
            "click ",  # "click venkat" is explicit
            "open ",   # "open chrome" is explicit
            "type ",   # "type hello" is explicit
        ]
        
        if any(pattern in command_lower for pattern in explicit_patterns):
            return False
        
        # If command uses pronouns/follow-ups, use context
        follow_up_words = ["it", "that", "him", "her", "the file", "the app"]
        if any(word in command_lower for word in follow_up_words):
            return True
        
        return False
    
    def clear_context(self):
        """Clear all context"""
        self.context = {
            "last_active_app": None,
            "last_active_window": None,
            "last_active_file": None,
            "last_active_contact": None,
            "last_action": None,
            "last_target": None,
            "context_timestamp": 0
        }
        logging.info("[CONTEXT] Context cleared")

