"""
Safety & Permission Layer - Prevent dangerous automation
"""

import logging
from typing import Dict, List, Tuple, Optional

class SafetyLayer:
    """
    Require confirmation for:
    - File deletion
    - Terminal commands
    - Sending messages to unknown contacts
    - Bulk actions
    """
    
    def __init__(self):
        self.safety_checks = []
        self.confirmed_actions = set()  # Hash of confirmed actions
    
    def check_action_safety(self, command: str, intent: Dict) -> Tuple[bool, Optional[str]]:
        """
        Check if action requires confirmation.
        
        Returns:
            (requires_confirmation, reason)
        """
        command_lower = command.lower()
        itype = intent.get("type")
        
        # File deletion
        if itype == "file":
            steps = intent.get("steps", [])
            for step in steps:
                if step.get("action") == "delete":
                    return True, "File deletion requires confirmation"
        
        # Terminal/system commands (if implemented)
        if "terminal" in command_lower or "cmd" in command_lower or "powershell" in command_lower:
            return True, "Terminal commands require confirmation"
        
        # Sending messages
        if "send message" in command_lower or "send" in command_lower:
            # Could check if contact is known
            return True, "Sending messages requires confirmation"
        
        # Bulk actions
        if any(word in command_lower for word in ["all", "every", "bulk", "multiple"]):
            return True, "Bulk actions require confirmation"
        
        # Unknown contacts (if we can detect)
        if itype == "click":
            target = intent.get("target", "")
            # Could check if contact is in memory
            # For now, allow but could be extended
        
        return False, None
    
    def confirm_action(self, action_hash: str) -> bool:
        """Confirm an action (stores confirmation)"""
        self.confirmed_actions.add(action_hash)
        logging.info(f"[SAFETY] Action confirmed: {action_hash}")
        return True
    
    def is_confirmed(self, action_hash: str) -> bool:
        """Check if action is already confirmed"""
        return action_hash in self.confirmed_actions
    
    def _hash_action(self, command: str, intent: Dict) -> str:
        """Generate hash for action (simple hash for now)"""
        import hashlib
        action_str = f"{command}|{str(intent)}"
        return hashlib.md5(action_str.encode()).hexdigest()[:8]
    
    def requires_confirmation(self, command: str, intent: Dict) -> Tuple[bool, str, str]:
        """
        Check if action requires confirmation.
        
        Returns:
            (requires, reason, action_hash)
        """
        action_hash = self._hash_action(command, intent)
        
        # Check if already confirmed
        if self.is_confirmed(action_hash):
            return False, "", action_hash
        
        # Check safety
        requires, reason = self.check_action_safety(command, intent)
        
        if requires:
            logging.info(f"[SAFETY] Action requires confirmation: {reason}")
        
        return requires, reason, action_hash

