"""
Repeat Last Action - Avoid repeating commands
"""

import logging
import time
from typing import Dict, Optional

class RepeatLastAction:
    """
    Support:
    - repeat last
    - do that again
    
    Rules:
    - Only repeat successful actions
    - Never repeat destructive actions
    """
    
    def __init__(self):
        self.last_action = None
        self.last_command = None
        self.last_intent = None
        self.last_success = False
        self.timestamp = 0
    
    def record_action(self, command: str, intent: Dict, success: bool):
        """Record last action"""
        # Check if action is safe to repeat
        if self._is_safe_to_repeat(intent):
            self.last_action = {
                "command": command,
                "intent": intent.copy(),
                "success": success,
                "timestamp": time.time()
            }
            self.last_command = command
            self.last_intent = intent.copy()
            self.last_success = success
            self.timestamp = time.time()
            logging.debug(f"[REPEAT] Recorded action: {command} (success: {success})")
        else:
            logging.debug(f"[REPEAT] Action not safe to repeat, not recording")
    
    def can_repeat(self) -> bool:
        """Check if last action can be repeated"""
        if not self.last_action or not self.last_success:
            return False
        
        # Don't repeat if action is too old (5 minutes)
        if time.time() - self.timestamp > 300:
            return False
        
        return True
    
    def get_last_action(self) -> Optional[Dict]:
        """Get last action details"""
        if self.can_repeat():
            return self.last_action.copy()
        return None
    
    def _is_safe_to_repeat(self, intent: Dict) -> bool:
        """Check if action is safe to repeat"""
        itype = intent.get("type", "")
        action = intent.get("action", "")
        command_lower = str(intent).lower()
        
        # Destructive actions should never be repeated
        destructive_keywords = ["delete", "remove", "rm", "uninstall", "format"]
        if any(keyword in command_lower for keyword in destructive_keywords):
            return False
        
        # File operations that modify files
        if itype == "file":
            steps = intent.get("steps", [])
            for step in steps:
                if step.get("action") in ["delete", "remove"]:
                    return False
        
        return True

