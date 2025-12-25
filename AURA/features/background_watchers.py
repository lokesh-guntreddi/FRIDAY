"""
Background Event Watchers - Passive intelligence monitoring
Run in background threads, never block user commands
"""

import logging
import threading
import time
from typing import Callable, List, Dict
from .global_context import GlobalContextMemory

class BackgroundWatchers:
    """
    Enable passive intelligence.
    
    Watch:
    - App open / close
    - Window focus change
    - File creation / downloads
    - App crashes
    
    Rules:
    - Run in background threads
    - Never block user commands
    - Update context silently
    """
    
    def __init__(self, context: GlobalContextMemory):
        self.context = context
        self.watchers = []
        self.running = False
        self._watcher_thread = None
    
    def start(self):
        """Start background watchers"""
        if self.running:
            return
        
        self.running = True
        self._watcher_thread = threading.Thread(target=self._watcher_loop, daemon=True)
        self._watcher_thread.start()
        logging.info("[WATCHERS] Background watchers started")
    
    def stop(self):
        """Stop background watchers"""
        self.running = False
        if self._watcher_thread:
            self._watcher_thread.join(timeout=1.0)
        logging.info("[WATCHERS] Background watchers stopped")
    
    def _watcher_loop(self):
        """Main watcher loop (runs in background thread)"""
        last_window = None
        last_app = None
        
        while self.running:
            try:
                # Watch window focus changes
                current_context = self.context.get_context()
                current_window = current_context.get("active_window")
                current_app = current_context.get("active_app")
                
                if current_window != last_window:
                    if last_window:
                        logging.debug(f"[WATCHERS] Window focus changed: {last_window} → {current_window}")
                    last_window = current_window
                
                if current_app != last_app:
                    if last_app:
                        logging.debug(f"[WATCHERS] App changed: {last_app} → {current_app}")
                    last_app = current_app
                
                # Check for file downloads (could be extended)
                # Check for app crashes (could be extended)
                
                time.sleep(2.0)  # Check every 2 seconds
                
            except Exception as e:
                logging.error(f"[WATCHERS] Watcher loop error: {e}")
                time.sleep(5.0)  # Wait longer on error
    
    def register_watcher(self, name: str, callback: Callable, interval: float = 5.0):
        """Register a custom watcher"""
        self.watchers.append({
            "name": name,
            "callback": callback,
            "interval": interval,
            "last_run": 0
        })
        logging.info(f"[WATCHERS] Registered watcher: {name}")

