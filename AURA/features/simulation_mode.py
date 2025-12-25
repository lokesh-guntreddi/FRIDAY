"""
Simulation Mode - Preview actions before executing
"""

import logging
from typing import List, Dict, Optional

class SimulationMode:
    """
    Explain what FRIDAY will do before executing.
    
    Simulation is:
    - Optional for normal actions
    - Mandatory for destructive actions
    """
    
    def __init__(self):
        self.simulation_history = []
    
    def simulate_actions(self, actions: List[Dict], action_type: str = "normal") -> Dict:
        """
        Generate simulation description of actions.
        
        Returns:
            {
                "description": "I will:\n1. Open WhatsApp\n2. Click John\n3. Type hello",
                "requires_confirmation": bool
            }
        """
        destructive_actions = ["delete", "remove", "send", "post", "publish"]
        requires_confirmation = action_type == "destructive" or any(
            any(destructive in str(action).lower() for destructive in destructive_actions)
            for action in actions
        )
        
        description_lines = ["I will:"]
        for i, action in enumerate(actions, 1):
            action_desc = self._describe_action(action)
            description_lines.append(f"{i}. {action_desc}")
        
        description = "\n".join(description_lines)
        
        logging.info(f"[SIMULATION] Simulated {len(actions)} actions (confirmation: {requires_confirmation})")
        
        return {
            "description": description,
            "requires_confirmation": requires_confirmation,
            "action_count": len(actions)
        }
    
    def _describe_action(self, action: Dict) -> str:
        """Convert action dict to human-readable description"""
        action_type = action.get("action", "")
        target = action.get("target", "")
        
        if action_type == "open_app":
            return f"Open {target}"
        elif action_type == "navigate":
            return f"Navigate to {target}"
        elif action_type == "click":
            return f"Click {target}"
        elif action_type == "type":
            text_preview = target[:30] + "..." if len(target) > 30 else target
            return f"Type '{text_preview}'"
        elif action_type == "press_key":
            return f"Press {target}"
        elif action_type == "delete":
            return f"Delete {target}"
        elif action_type == "send":
            return f"Send message to {target}"
        else:
            return f"{action_type} {target}"
    
    def should_simulate(self, command: str, intent: Dict) -> bool:
        """Determine if simulation should be shown"""
        command_lower = command.lower()
        
        # Destructive actions always require simulation
        destructive_keywords = ["delete", "remove", "send message", "post", "publish"]
        if any(keyword in command_lower for keyword in destructive_keywords):
            return True
        
        # Multi-step commands
        if "and" in command_lower or "then" in command_lower:
            return True
        
        # File operations
        if intent.get("type") == "file":
            action = intent.get("action", "")
            if action in ["delete", "remove"]:
                return True
        
        return False

