"""
Task Automation System - Use System Tracker to Automate Tasks
React to system events and perform tasks automatically
"""

import logging
import time
from typing import Dict, Callable, List, Optional
from live_control.system_event_tracker import SystemEventTracker
from logic import process_command

class TaskAutomation:
    """
    Automate tasks based on system events.
    
    Examples:
    - When Chrome opens → automatically maximize it
    - When window focus changes → update context
    - When app closes → perform cleanup
    - When file is created → process it
    """
    
    def __init__(self):
        self.tracker = SystemEventTracker()
        self.tasks = {
            "app_open": [],
            "app_close": [],
            "window_focus": [],
            "file_created": [],
            "download_complete": []
        }
        self.running = False
    
    def register_task(self, event_type: str, condition: Callable[[Dict], bool], action: Callable[[Dict], None], description: str = ""):
        """
        Register a task to execute when an event occurs.
        
        Args:
            event_type: "app_open" | "app_close" | "window_focus" | "file_created" | "download_complete"
            condition: Function(event_data) -> bool (returns True if task should run)
            action: Function(event_data) -> None (the task to execute)
            description: Human-readable description of the task
        
        Example:
            def when_chrome_opens(event_data):
                return event_data.get("app") == "chrome"
            
            def maximize_chrome(event_data):
                from window_manager import safe_maximize_if_needed
                safe_maximize_if_needed()
            
            automation.register_task("app_open", when_chrome_opens, maximize_chrome, "Maximize Chrome when it opens")
        """
        if event_type not in self.tasks:
            logging.error(f"[TASK AUTOMATION] Unknown event type: {event_type}")
            return
        
        task = {
            "condition": condition,
            "action": action,
            "description": description
        }
        self.tasks[event_type].append(task)
        logging.info(f"[TASK AUTOMATION] Registered task: {description} for {event_type}")
    
    def start(self):
        """Start the automation system"""
        if self.running:
            return
        
        # Subscribe to all event types
        self.tracker.subscribe("app_open", self._handle_app_open)
        self.tracker.subscribe("app_close", self._handle_app_close)
        self.tracker.subscribe("window_focus", self._handle_window_focus)
        self.tracker.subscribe("file_created", self._handle_file_created)
        self.tracker.subscribe("download_complete", self._handle_download_complete)
        
        # Start the tracker
        self.tracker.start()
        self.running = True
        logging.info("[TASK AUTOMATION] Task automation system started")
    
    def stop(self):
        """Stop the automation system"""
        self.tracker.stop()
        self.running = False
        logging.info("[TASK AUTOMATION] Task automation system stopped")
    
    def _execute_tasks(self, event_type: str, event_data: Dict):
        """Execute all tasks registered for an event type"""
        for task in self.tasks[event_type]:
            try:
                # Check condition
                if task["condition"](event_data):
                    logging.info(f"[TASK AUTOMATION] Executing task: {task['description']}")
                    # Execute action
                    task["action"](event_data)
            except Exception as e:
                logging.error(f"[TASK AUTOMATION] Task execution error: {e}")
    
    def _handle_app_open(self, event_data: Dict):
        """Handle app_open events"""
        logging.debug(f"[TASK AUTOMATION] App opened: {event_data}")
        self._execute_tasks("app_open", event_data)
    
    def _handle_app_close(self, event_data: Dict):
        """Handle app_close events"""
        logging.debug(f"[TASK AUTOMATION] App closed: {event_data}")
        self._execute_tasks("app_close", event_data)
    
    def _handle_window_focus(self, event_data: Dict):
        """Handle window_focus events"""
        logging.debug(f"[TASK AUTOMATION] Window focus changed: {event_data}")
        self._execute_tasks("window_focus", event_data)
    
    def _handle_file_created(self, event_data: Dict):
        """Handle file_created events"""
        logging.debug(f"[TASK AUTOMATION] File created: {event_data}")
        self._execute_tasks("file_created", event_data)
    
    def _handle_download_complete(self, event_data: Dict):
        """Handle download_complete events"""
        logging.debug(f"[TASK AUTOMATION] Download complete: {event_data}")
        self._execute_tasks("download_complete", event_data)
    
    def list_tasks(self) -> Dict[str, List[str]]:
        """List all registered tasks"""
        return {
            event_type: [task["description"] for task in tasks]
            for event_type, tasks in self.tasks.items()
            if tasks
        }
    
    def remove_task(self, event_type: str, description: str):
        """Remove a task by description"""
        if event_type not in self.tasks:
            return False
        
        original_count = len(self.tasks[event_type])
        self.tasks[event_type] = [
            task for task in self.tasks[event_type]
            if task["description"] != description
        ]
        
        removed = len(self.tasks[event_type]) < original_count
        if removed:
            logging.info(f"[TASK AUTOMATION] Removed task: {description}")
        return removed


# Global instance
_automation_instance = None

def get_automation() -> TaskAutomation:
    """Get or create the global TaskAutomation instance"""
    global _automation_instance
    if _automation_instance is None:
        _automation_instance = TaskAutomation()
    return _automation_instance

