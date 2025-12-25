"""
MemoryAgent - Long-term persistent memory
Stores corrections, contacts, aliases, preferences
"""

import logging
import json
import os
from typing import Dict, List, Optional

class MemoryAgent:
    """
    Persistent memory for:
    - Corrections (user feedback)
    - Frequent contacts
    - Alias mappings
    - User preferences
    """
    
    def __init__(self, memory_file: str = None):
        if memory_file is None:
            memory_file = os.path.join(
                os.path.expanduser("~"),
                "Desktop",
                ".friday_memory.json"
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
                logging.error(f"[MEMORY] Load error: {e}")
        
        # Default memory structure
        return {
            "corrections": [],
            "contacts": {},
            "aliases": {},
            "preferences": {}
        }
    
    def _save_memory(self):
        """Save memory to file"""
        try:
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.memory, f, indent=2)
        except Exception as e:
            logging.error(f"[MEMORY] Save error: {e}")
    
    def add_correction(self, original: str, corrected: str):
        """Record a user correction"""
        self.memory["corrections"].append({
            "original": original,
            "corrected": corrected
        })
        # Keep last 50 corrections
        if len(self.memory["corrections"]) > 50:
            self.memory["corrections"].pop(0)
        self._save_memory()
        logging.info(f"[MEMORY] Correction recorded: {original} -> {corrected}")
    
    def add_contact(self, name: str, alias: str = None):
        """Add a frequent contact"""
        self.memory["contacts"][name.lower()] = {
            "name": name,
            "alias": alias or name,
            "count": self.memory["contacts"].get(name.lower(), {}).get("count", 0) + 1
        }
        self._save_memory()
        logging.info(f"[MEMORY] Contact added: {name}")
    
    def get_contact(self, name: str) -> Optional[str]:
        """Get contact alias or name"""
        contact = self.memory["contacts"].get(name.lower())
        if contact:
            return contact.get("alias") or contact.get("name")
        return None
    
    def add_alias(self, alias: str, target: str):
        """Add an alias mapping"""
        self.memory["aliases"][alias.lower()] = target
        self._save_memory()
        logging.info(f"[MEMORY] Alias added: {alias} -> {target}")
    
    def resolve_alias(self, alias: str) -> Optional[str]:
        """Resolve alias to target"""
        return self.memory["aliases"].get(alias.lower())
    
    def set_preference(self, key: str, value: any):
        """Set a user preference"""
        self.memory["preferences"][key] = value
        self._save_memory()
        logging.info(f"[MEMORY] Preference set: {key} = {value}")
    
    def get_preference(self, key: str, default: any = None) -> any:
        """Get a user preference"""
        return self.memory["preferences"].get(key, default)
    
    def get_frequent_contacts(self, limit: int = 10) -> List[str]:
        """Get most frequent contacts"""
        contacts = sorted(
            self.memory["contacts"].values(),
            key=lambda x: x.get("count", 0),
            reverse=True
        )
        return [c["name"] for c in contacts[:limit]]

