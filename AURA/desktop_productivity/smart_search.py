"""
Smart Search - One command to search everything
"""

import logging
import os
from typing import Dict, Optional
from desktop_intelligence import ActiveWindowIntelligence

class SmartSearch:
    """
    Decide search target automatically:
    - Files → File search
    - Apps → App search
    - Web → Browser search
    - Open browser only when needed
    """
    
    def __init__(self, window_intel: ActiveWindowIntelligence):
        self.window_intel = window_intel
    
    def determine_search_type(self, query: str) -> Dict:
        """
        Determine what type of search to perform.
        
        Returns:
            {
                "type": "file" | "app" | "web",
                "query": str,
                "reason": str
            }
        """
        query_lower = query.lower()
        
        # File indicators
        file_indicators = [".txt", ".pdf", ".doc", ".jpg", ".png", "file", "document"]
        if any(indicator in query_lower for indicator in file_indicators):
            return {
                "type": "file",
                "query": query,
                "reason": "Query contains file indicators"
            }
        
        # App indicators
        app_indicators = ["app", "application", "program", "software"]
        common_apps = ["chrome", "notepad", "calculator", "word", "excel"]
        if any(indicator in query_lower for indicator in app_indicators) or \
           any(app in query_lower for app in common_apps):
            return {
                "type": "app",
                "query": query,
                "reason": "Query indicates app search"
            }
        
        # Default to web search
        return {
            "type": "web",
            "query": query,
            "reason": "Default to web search"
        }
    
    def execute_search(self, query: str) -> str:
        """
        Execute smart search.
        
        Returns:
            response: str
        """
        search_info = self.determine_search_type(query)
        search_type = search_info["type"]
        
        logging.info(f"[SEARCH] Smart search: {search_type} for '{query}' ({search_info['reason']})")
        
        if search_type == "file":
            # File search (could be extended with actual file search)
            return f"Searching files for: {query}"
        
        elif search_type == "app":
            # App search (use existing app launch)
            # Extract app name from query
            app_name = query
            for word in ["app", "application", "open", "launch"]:
                app_name = app_name.replace(word, "").strip()
            
            # Use existing app launch logic
            try:
                from app_launcher import open_app_via_search
                open_app_via_search(app_name)
                return f"Opened {app_name}"
            except Exception as e:
                logging.error(f"[SEARCH] App launch failed: {e}")
                return f"Failed to open {app_name}"
        
        else:  # web
            # Web search (use existing browser search)
            try:
                from browser_actions import chrome_search
                chrome_search(query)
                return f"Searched web for: {query}"
            except Exception as e:
                logging.error(f"[SEARCH] Web search failed: {e}")
                return f"Failed to search web for: {query}"

