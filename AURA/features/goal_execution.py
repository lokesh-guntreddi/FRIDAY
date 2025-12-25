"""
Goal-Based Execution - Convert goals into step lists
Planner that does NOT execute actions
"""

import logging
import time
from typing import List, Dict, Optional
from ai_chat import ask_general

class GoalExecution:
    """
    Convert high-level goals into step lists.
    
    Behavior:
    - Convert goals like "send a message to John" into steps
    - Output: ["open app", "navigate", "type", "click", "verify"]
    
    Rules:
    - Planner MUST NOT execute actions
    - Existing single-step commands bypass planner
    """
    
    def __init__(self):
        self.plan_history = []
    
    def plan_goal(self, goal: str, context: Dict = None) -> Optional[List[Dict]]:
        """
        Convert a goal into a step list.
        Returns list of step dicts or None if planning fails.
        """
        logging.info(f"[GOAL] Planning goal: {goal}")
        
        try:
            context_str = ""
            if context:
                context_str = f"""
Current context:
- App: {context.get('active_app', 'None')}
- Site: {context.get('active_site', 'None')}
- Window: {context.get('active_window', 'None')}
- Contact: {context.get('active_contact', 'None')}"""
            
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
- wait: Wait for a moment (seconds)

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
            start = response.find("[")
            end = response.rfind("]") + 1
            
            if start == -1 or end == 0:
                logging.warning("[GOAL] No JSON array found in response")
                return None
            
            try:
                steps = json.loads(response[start:end])
                if not isinstance(steps, list):
                    logging.warning("[GOAL] Response is not a list")
                    return None
                
                logging.info(f"[GOAL] Created plan with {len(steps)} steps")
                self._record_plan(goal, steps)
                return steps
                
            except json.JSONDecodeError as e:
                logging.error(f"[GOAL] JSON parse error: {e}")
                return None
                
        except Exception as e:
            logging.error(f"[GOAL] Planning error: {e}")
            return None
    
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

