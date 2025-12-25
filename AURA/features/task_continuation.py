"""
Task Continuation & Resume - Resume unfinished tasks automatically
"""

import logging
import time
from typing import Dict, List, Optional
from .global_context import GlobalContextMemory

class TaskContinuation:
    """
    Resume unfinished tasks automatically.
    
    Tracks:
    - Goal
    - Current step index
    - Resumes when app/context becomes valid again
    - Never restarts completed steps
    """
    
    def __init__(self, context: GlobalContextMemory):
        self.context = context
        self.active_tasks = {}  # task_id -> task_data
        self._last_check = 0
        self._check_interval = 5.0  # Check every 5 seconds
    
    def start_task(self, task_id: str, goal: str, steps: List[Dict], context_snapshot: Dict):
        """Start tracking a new task"""
        self.active_tasks[task_id] = {
            "goal": goal,
            "steps": steps,
            "current_step": 0,
            "context_snapshot": context_snapshot,
            "started_at": time.time(),
            "last_activity": time.time()
        }
        logging.info(f"[TASK] Started task: {task_id} ({goal})")
    
    def update_task_progress(self, task_id: str, step_index: int):
        """Update task progress"""
        if task_id in self.active_tasks:
            self.active_tasks[task_id]["current_step"] = step_index
            self.active_tasks[task_id]["last_activity"] = time.time()
            logging.debug(f"[TASK] Progress: {task_id} → step {step_index}")
    
    def complete_task(self, task_id: str):
        """Mark task as complete"""
        if task_id in self.active_tasks:
            task = self.active_tasks.pop(task_id)
            duration = time.time() - task["started_at"]
            logging.info(f"[TASK] Completed: {task_id} in {duration:.1f}s")
            return True
        return False
    
    def can_resume_task(self, task_id: str) -> bool:
        """Check if task can be resumed (context matches)"""
        if task_id not in self.active_tasks:
            return False
        
        task = self.active_tasks[task_id]
        current_context = self.context.get_context()
        required_context = task.get("context_snapshot", {})
        
        # Check if required app is active
        required_app = required_context.get("active_app")
        if required_app and current_context.get("active_app") != required_app:
            return False
        
        # Check if required site is active
        required_site = required_context.get("active_site")
        if required_site and current_context.get("active_site") != required_site:
            return False
        
        return True
    
    def get_next_step(self, task_id: str) -> Optional[Dict]:
        """Get next step for task"""
        if task_id not in self.active_tasks:
            return None
        
        task = self.active_tasks[task_id]
        current_step = task["current_step"]
        steps = task["steps"]
        
        if current_step < len(steps):
            return steps[current_step]
        return None
    
    def check_and_resume_tasks(self):
        """Background check for tasks that can be resumed"""
        current_time = time.time()
        if current_time - self._last_check < self._check_interval:
            return
        
        self._last_check = current_time
        
        # Check if any tasks can be resumed
        for task_id, task in list(self.active_tasks.items()):
            # Skip if recently active (within last minute)
            if current_time - task["last_activity"] < 60:
                continue
            
            if self.can_resume_task(task_id):
                logging.info(f"[TASK] Task {task_id} can be resumed")
                # Could trigger resume here, but for now just log
                # Actual resume would be triggered by user command or explicit resume
    
    def get_active_task_count(self) -> int:
        """Get number of active tasks"""
        return len(self.active_tasks)

