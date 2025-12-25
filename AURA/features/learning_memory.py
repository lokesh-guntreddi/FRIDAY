"""
Self-Learning Memory - FRIDAY improves without retraining
"""

import logging
import json
import os
import time
from typing import Dict, List, Optional

class LearningMemory:
    """
    Store:
    - Contact aliases
    - User corrections
    - Preferred apps
    - Successful workflows
    - Failed click areas
    
    Storage:
    - JSON or SQLite
    - Non-blocking
    - Optional (system works without it)
    """
    
    def __init__(self, memory_file: str = None):
        if memory_file is None:
            memory_file = os.path.join(
                os.path.expanduser("~"),
                "Desktop",
                ".friday_learning.json"
            )
        
        self.memory_file = memory_file
        self.memory = self._load_memory()
    
    def _load_memory(self) -> Dict:
        """Load memory from file"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logging.error(f"[LEARNING] Load error: {e}")
        
        return {
            "aliases": {},
            "corrections": [],
            "preferences": {},
            "workflows": [],
            "failed_clicks": []
        }
    
    def _save_memory(self):
        """Save memory to file (non-blocking)"""
        try:
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.memory, f, indent=2)
        except Exception as e:
            logging.debug(f"[LEARNING] Save error (non-critical): {e}")
    
    def add_alias(self, alias: str, target: str):
        """Add contact alias"""
        self.memory["aliases"][alias.lower()] = target
        self._save_memory()
        logging.info(f"[LEARNING] Alias added: {alias} → {target}")
    
    def resolve_alias(self, alias: str) -> Optional[str]:
        """Resolve alias to target"""
        return self.memory["aliases"].get(alias.lower())
    
    def add_correction(self, original: str, corrected: str):
        """Record user correction"""
        self.memory["corrections"].append({
            "original": original,
            "corrected": corrected,
            "timestamp": time.time()
        })
        # Keep last 100 corrections
        if len(self.memory["corrections"]) > 100:
            self.memory["corrections"].pop(0)
        self._save_memory()
        logging.info(f"[LEARNING] Correction recorded: {original} → {corrected}")
    
    def add_preference(self, key: str, value: any):
        """Store user preference"""
        self.memory["preferences"][key] = value
        self._save_memory()
        logging.debug(f"[LEARNING] Preference stored: {key} = {value}")
    
    def get_preference(self, key: str, default: any = None) -> any:
        """Get user preference"""
        return self.memory["preferences"].get(key, default)
    
    def record_workflow(self, workflow: Dict):
        """Record successful workflow"""
        self.memory["workflows"].append({
            **workflow,
            "timestamp": time.time()
        })
        # Keep last 50 workflows
        if len(self.memory["workflows"]) > 50:
            self.memory["workflows"].pop(0)
        self._save_memory()
    
    def record_failed_click(self, target: str, x: int, y: int, reason: str):
        """Record failed click location"""
        self.memory["failed_clicks"].append({
            "target": target,
            "x": x,
            "y": y,
            "reason": reason,
            "timestamp": time.time()
        })
        # Keep last 100 failed clicks
        if len(self.memory["failed_clicks"]) > 100:
            self.memory["failed_clicks"].pop(0)
        self._save_memory()
        logging.debug(f"[LEARNING] Failed click recorded: {target} at ({x}, {y})")

