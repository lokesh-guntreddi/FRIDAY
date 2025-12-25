"""
Auto Resume Work - Save startup time every day
"""

import logging
import os
import json
import time
from typing import List, Dict, Optional

class AutoResumeWork:
    """
    Support:
    - resume work
    - continue yesterday work
    
    Behavior:
    - Restore apps & files from last session
    - Ask confirmation if many apps
    """
    
    def __init__(self, session_file: str = None):
        if session_file is None:
            session_file = os.path.join(
                os.path.expanduser("~"),
                "Desktop",
                ".friday_session.json"
            )
        
        self.session_file = session_file
        self.current_session = {
            "apps": [],
            "files": [],
            "timestamp": time.time(),
            "date": time.strftime("%Y-%m-%d")
        }
    
    def save_session(self):
        """Save current session"""
        try:
            with open(self.session_file, "w", encoding="utf-8") as f:
                json.dump(self.current_session, f, indent=2)
            logging.debug(f"[RESUME] Session saved: {len(self.current_session['apps'])} apps")
        except Exception as e:
            logging.error(f"[RESUME] Save error: {e}")
    
    def load_session(self) -> Optional[Dict]:
        """Load last session"""
        if os.path.exists(self.session_file):
            try:
                with open(self.session_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logging.error(f"[RESUME] Load error: {e}")
        return None
    
    def record_app_open(self, app: str):
        """Record app being opened"""
        if app and app not in self.current_session["apps"]:
            self.current_session["apps"].append(app)
            self.current_session["timestamp"] = time.time()
            self.save_session()
    
    def record_file_open(self, file_path: str):
        """Record file being opened"""
        if file_path and file_path not in self.current_session["files"]:
            self.current_session["files"].append(file_path)
            # Keep last 10 files
            if len(self.current_session["files"]) > 10:
                self.current_session["files"].pop(0)
            self.save_session()
    
    def resume_work(self, max_apps: int = 5) -> Dict:
        """
        Resume work from last session.
        
        Returns:
            {
                "apps_to_restore": list,
                "files_to_restore": list,
                "requires_confirmation": bool
            }
        """
        session = self.load_session()
        if not session:
            return {"apps_to_restore": [], "files_to_restore": [], "requires_confirmation": False}
        
        apps = session.get("apps", [])
        files = session.get("files", [])
        
        requires_confirmation = len(apps) > max_apps
        
        return {
            "apps_to_restore": apps[:max_apps],
            "files_to_restore": files[:10],
            "requires_confirmation": requires_confirmation,
            "session_date": session.get("date", "Unknown")
        }
    
    def restore_session(self, apps: List[str] = None, files: List[str] = None) -> str:
        """Restore apps and files from session"""
        if not apps:
            apps = []
        if not files:
            files = []
        
        restored = []
        
        # Restore apps
        for app in apps:
            try:
                from app_launcher import open_app_via_search
                open_app_via_search(app)
                restored.append(f"Opened {app}")
                time.sleep(1)  # Wait between app launches
            except Exception as e:
                logging.error(f"[RESUME] Failed to restore app {app}: {e}")
        
        # Restore files (could be extended)
        for file_path in files:
            if os.path.exists(file_path):
                try:
                    os.startfile(file_path)
                    restored.append(f"Opened {os.path.basename(file_path)}")
                except Exception as e:
                    logging.error(f"[RESUME] Failed to restore file {file_path}: {e}")
        
        if restored:
            logging.info(f"[RESUME] Restored {len(restored)} items")
            return f"Restored: {', '.join(restored[:5])}"
        else:
            return "Nothing to restore"

