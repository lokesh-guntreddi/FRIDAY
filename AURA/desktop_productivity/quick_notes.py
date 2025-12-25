"""
Quick Notes Anywhere - Capture thoughts instantly
"""

import logging
import os
import json
import time
from typing import List, Dict
from datetime import datetime

class QuickNotes:
    """
    Support:
    - note <text>
    - remember this
    
    Rules:
    - Plain text only
    - Store timestamp + active app
    - Lightweight storage
    """
    
    def __init__(self, notes_file: str = None):
        if notes_file is None:
            notes_file = os.path.join(
                os.path.expanduser("~"),
                "Desktop",
                ".friday_notes.json"
            )
        
        self.notes_file = notes_file
        self.notes = self._load_notes()
    
    def _load_notes(self) -> List[Dict]:
        """Load notes from file"""
        if os.path.exists(self.notes_file):
            try:
                with open(self.notes_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logging.error(f"[NOTES] Load error: {e}")
        
        return []
    
    def _save_notes(self):
        """Save notes to file"""
        try:
            with open(self.notes_file, "w", encoding="utf-8") as f:
                json.dump(self.notes, f, indent=2)
        except Exception as e:
            logging.error(f"[NOTES] Save error: {e}")
    
    def add_note(self, text: str, active_app: str = None):
        """Add a quick note"""
        note = {
            "text": text,
            "timestamp": time.time(),
            "date": datetime.now().isoformat(),
            "active_app": active_app or "Unknown"
        }
        
        self.notes.insert(0, note)
        
        # Keep last 100 notes
        if len(self.notes) > 100:
            self.notes.pop()
        
        self._save_notes()
        logging.info(f"[NOTES] Added note: {text[:50]}...")
    
    def get_recent_notes(self, limit: int = 10) -> List[Dict]:
        """Get recent notes"""
        return self.notes[:limit]
    
    def search_notes(self, keyword: str) -> List[Dict]:
        """Search notes by keyword"""
        keyword_lower = keyword.lower()
        results = []
        
        for note in self.notes:
            if keyword_lower in note.get("text", "").lower():
                results.append(note)
        
        return results

