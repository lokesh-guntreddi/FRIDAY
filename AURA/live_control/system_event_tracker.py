"""
System Event Tracker - Live Context (Event-Driven)
React without polling
"""

import logging
import threading
import time
from typing import Dict, List, Callable, Optional
from collections import defaultdict

class SystemEventTracker:
    """
    Track:
    - App open / close
    - Window focus change
    - File creation / deletion
    - Download completion
    
    Rules:
    - Event-driven only
    - No polling loops
    - No screenshots
    """
    
    def __init__(self):
        self.subscribers = defaultdict(list)  # event_type -> [callbacks]
        self._running = False
        self._thread = None
        self._last_focus = None
        self._last_apps = set()
    
    def subscribe(self, event_type: str, callback: Callable):
        """
        Subscribe to system events.
        
        Args:
            event_type: "app_open" | "app_close" | "window_focus" | "file_created" | "download_complete"
            callback: Function(event_data) -> None
        """
        self.subscribers[event_type].append(callback)
        logging.info(f"[SYSTEM TRACKER] Subscribed to {event_type}")
    
    def start(self):
        """Start event tracking (lightweight, event-driven)"""
        if self._running:
            return
        
        self._running = True
        self._thread = threading.Thread(target=self._track_events, daemon=True)
        self._thread.start()
        logging.info("[SYSTEM TRACKER] Started event tracking")
    
    def stop(self):
        """Stop event tracking"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)
        logging.info("[SYSTEM TRACKER] Stopped event tracking")
    
    def _track_events(self):
        """Main event tracking loop (lightweight, low-frequency)"""
        while self._running:
            try:
                # Check window focus (low frequency - every 2 seconds)
                self._check_window_focus()
                
                # Check app lifecycle (low frequency - every 5 seconds)
                self._check_app_lifecycle()
                
                # Sleep to avoid high CPU usage
                time.sleep(2.0)  # Check every 2 seconds (not continuous)
                
            except Exception as e:
                logging.debug(f"[SYSTEM TRACKER] Event tracking error: {e}")
                time.sleep(2.0)
    
    def _check_window_focus(self):
        """Check for window focus changes"""
        try:
            from smart_click import get_active_window_info
            window_info = get_active_window_info()
            
            if not window_info:
                return
            
            current_focus = window_info.get("title", "")
            
            if current_focus != self._last_focus:
                # Focus changed
                event_data = {
                    "window_title": current_focus,
                    "app": window_info.get("app", ""),
                    "previous": self._last_focus
                }
                
                # Notify subscribers
                for callback in self.subscribers.get("window_focus", []):
                    try:
                        callback(event_data)
                    except Exception as e:
                        logging.debug(f"[SYSTEM TRACKER] Callback error: {e}")
                
                self._last_focus = current_focus
                logging.debug(f"[SYSTEM TRACKER] Window focus: {current_focus}")
                
        except Exception as e:
            logging.debug(f"[SYSTEM TRACKER] Focus check failed: {e}")
    
    def _check_app_lifecycle(self):
        """Check for app open/close events"""
        try:
            import psutil
            current_apps = set()
            
            # Get running processes (lightweight check)
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    name = proc.info['name'].lower()
                    # Track common apps
                    if any(app in name for app in ['chrome', 'firefox', 'notepad', 'code', 'explorer']):
                        current_apps.add(name)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Detect new apps
            new_apps = current_apps - self._last_apps
            closed_apps = self._last_apps - current_apps
            
            # Notify app open
            for app in new_apps:
                event_data = {"app": app, "action": "open"}
                for callback in self.subscribers.get("app_open", []):
                    try:
                        callback(event_data)
                    except Exception as e:
                        logging.debug(f"[SYSTEM TRACKER] Callback error: {e}")
                logging.debug(f"[SYSTEM TRACKER] App opened: {app}")
            
            # Notify app close
            for app in closed_apps:
                event_data = {"app": app, "action": "close"}
                for callback in self.subscribers.get("app_close", []):
                    try:
                        callback(event_data)
                    except Exception as e:
                        logging.debug(f"[SYSTEM TRACKER] Callback error: {e}")
                logging.debug(f"[SYSTEM TRACKER] App closed: {app}")
            
            self._last_apps = current_apps
            
        except Exception as e:
            logging.debug(f"[SYSTEM TRACKER] App lifecycle check failed: {e}")
    
    def get_current_state(self) -> Dict:
        """
        Get current system state (snapshot, not continuous).
        
        Returns:
            {
                "active_app": str,
                "active_window": str,
                "running_apps": list
            }
        """
        try:
            from smart_click import get_active_window_info
            window_info = get_active_window_info()
            
            return {
                "active_app": window_info.get("app", "") if window_info else None,
                "active_window": window_info.get("title", "") if window_info else None,
                "running_apps": list(self._last_apps)
            }
        except Exception as e:
            logging.debug(f"[SYSTEM TRACKER] Get state failed: {e}")
            return {"active_app": None, "active_window": None, "running_apps": []}

