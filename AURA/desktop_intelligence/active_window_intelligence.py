"""
Active App & Window Intelligence
FRIDAY must always know where it is acting
Read-only, non-blocking, no UI interaction
"""

import logging
import time
from typing import Dict, Optional
from smart_click import get_active_window_info

class ActiveWindowIntelligence:
    """
    Detect and expose active application and window information.
    
    Rules:
    - Read-only
    - No UI interaction
    - Non-blocking
    - If detection fails → return None
    """
    
    def __init__(self):
        self._cache = {}
        self._cache_timestamp = 0
        self._cache_ttl = 1.0  # Cache for 1 second
    
    def get_active_window_info(self) -> Optional[Dict]:
        """
        Get information about the currently active window.
        
        Returns:
            {
                "app": str,           # Application name
                "window_title": str,  # Window title
                "window_class": str,  # Window class
                "is_browser": bool,   # Is a browser
                "timestamp": float    # Detection timestamp
            }
            or None if detection fails
        """
        try:
            # Use cached result if recent
            current_time = time.time()
            if current_time - self._cache_timestamp < self._cache_ttl and self._cache:
                return self._cache.copy()
            
            # Get fresh window info
            window_info = get_active_window_info()
            if not window_info:
                return None
            
            # Extract and format
            result = {
                "app": self._extract_app_name(window_info),
                "window_title": window_info.get("title", "Unknown"),
                "window_class": window_info.get("class", "Unknown"),
                "is_browser": window_info.get("is_browser", False),
                "browser_type": window_info.get("browser_type"),
                "bounds": window_info.get("bounds", {}),
                "timestamp": current_time
            }
            
            # Cache result
            self._cache = result
            self._cache_timestamp = current_time
            
            logging.debug(f"[WINDOW] Active: {result['app']} - {result['window_title'][:50]}")
            return result
            
        except Exception as e:
            logging.debug(f"[WINDOW] Detection failed: {e}")
            return None
    
    def _extract_app_name(self, window_info: Dict) -> str:
        """Extract application name from window info"""
        title = window_info.get("title", "").lower()
        class_name = window_info.get("class", "").lower()
        
        # Try to identify app from title
        if "chrome" in title or "chrome" in class_name:
            return "chrome"
        elif "firefox" in title or "firefox" in class_name:
            return "firefox"
        elif "edge" in title or "msedge" in class_name:
            return "edge"
        elif "notepad" in title:
            return "notepad"
        elif "calculator" in title:
            return "calculator"
        elif "explorer" in title or "file explorer" in title:
            return "explorer"
        elif "friday" in title.lower():
            return "friday"
        
        # Default: use class name or title
        if class_name:
            return class_name.split(".")[-1] if "." in class_name else class_name
        
        return title[:30] if title else "Unknown"
    
    def is_browser_active(self) -> bool:
        """Check if a browser is currently active"""
        window_info = self.get_active_window_info()
        return window_info.get("is_browser", False) if window_info else False
    
    def get_active_app(self) -> Optional[str]:
        """Get active application name"""
        window_info = self.get_active_window_info()
        return window_info.get("app") if window_info else None
    
    def get_window_title(self) -> Optional[str]:
        """Get active window title"""
        window_info = self.get_active_window_info()
        return window_info.get("window_title") if window_info else None

