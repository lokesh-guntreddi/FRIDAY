"""
PlannerAgent - Converts high-level goals into step lists
NO execution, NO UI interaction - only planning
"""

import logging
import time
from typing import List, Dict
from ai_chat import ask_general

class PlannerAgent:
    """
    Converts high-level goals into actionable step lists.
    Example: "send a message to John" → ["open whatsapp", "click john", "type message", "click send"]
    """
    
    def __init__(self):
        self.plan_history = []
    
    def plan(self, goal: str, context: Dict = None) -> List[Dict]:
        """
        Create a plan for achieving a goal.
        Returns list of step dicts: [{"action": "open_app", "target": "whatsapp"}, ...]
        """
        logging.info(f"[PLANNER] Planning for goal: {goal}")
        
        try:
            context_str = ""
            if context:
                context_str = f"\nCurrent context:\n- App: {context.get('active_app', 'None')}\n- Site: {context.get('active_site', 'None')}\n- Window: {context.get('active_window', 'None')}"
            
            prompt = f"""You are a task planner for a desktop assistant.

Goal: {goal}
{context_str}

Break this goal down into a sequence of simple, executable steps.
Each step should be a single action that the assistant can perform.

Available actions:
- open_app: Open an application
- navigate: Navigate browser to URL or search
- click: Click an element
- type: Type text
- press_key: Press a keyboard key
- wait: Wait for a moment

Return ONLY a JSON array of steps, each with "action" and "target" fields.
Example:
[
  {{"action": "open_app", "target": "whatsapp"}},
  {{"action": "click", "target": "john"}},
  {{"action": "type", "target": "hello"}},
  {{"action": "click", "target": "send"}}
]

NO explanations, NO markdown, ONLY valid JSON array."""
            
            response = ask_general(prompt)
            
            # Extract JSON from response
            import json
            import re
            
            # Try to find JSON array
            start = response.find("[")
            end = response.rfind("]") + 1
            
            if start == -1 or end == 0:
                logging.warning("[PLANNER] No JSON array found in response")
                return []
            
            try:
                steps = json.loads(response[start:end])
                if not isinstance(steps, list):
                    logging.warning("[PLANNER] Response is not a list")
                    return []
                
                logging.info(f"[PLANNER] Created plan with {len(steps)} steps")
                self._record_plan(goal, steps)
                return steps
                
            except json.JSONDecodeError as e:
                logging.error(f"[PLANNER] JSON parse error: {e}")
                return []
                
        except Exception as e:
            logging.error(f"[PLANNER] Planning error: {e}")
            return []
    
    def _record_plan(self, goal: str, steps: List[Dict]):
        """Record plan in history"""
        self.plan_history.append({
            "goal": goal,
            "steps": steps,
            "timestamp": time.time()
        })
        # Keep last 20 plans
        if len(self.plan_history) > 20:
            self.plan_history.pop(0)

