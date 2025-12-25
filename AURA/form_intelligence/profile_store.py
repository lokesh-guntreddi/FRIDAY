"""
User Profile Store - Safe Local Storage

Stores reusable user data fields (name, email, etc.)
NEVER stores sensitive data (passwords, OTPs, banking info).
"""

import json
import os
import logging
from typing import Optional, Dict, Set
from pathlib import Path

# Blocked field keys (HARD RULE - never store these)
BLOCKED_FIELDS: Set[str] = {
    "password",
    "passwd",
    "pwd",
    "otp",
    "pin",
    "aadhaar",
    "aadhar",
    "ssn",
    "social_security",
    "pan",
    "bank",
    "card",
    "credit_card",
    "debit_card",
    "cvv",
    "cvc",
    "account_number",
    "routing",
    "medical",
    "health",
    "insurance",
    "drivers_license",
    "license_number",
}

# Allowed field keys (examples - can be extended)
ALLOWED_FIELDS: Set[str] = {
    "name",
    "first_name",
    "last_name",
    "full_name",
    "email",
    "phone",
    "mobile",
    "address",
    "city",
    "state",
    "zip",
    "postal_code",
    "country",
    "college",
    "university",
    "company",
    "organization",
    "job_title",
    "resume_path",
    "linkedin_url",
    "github_url",
    "website",
    "date_of_birth",
    "dob",
}

PROFILE_FILE = os.path.join(os.path.expanduser("~"), ".friday_profile.json")


class ProfileStore:
    """
    Safe local storage for user profile data.
    
    Rules:
    - Local only (JSON file)
    - Human-readable
    - Editable & deletable by user
    - No cloud sync
    - Never stores blocked fields
    """
    
    def __init__(self, profile_path: str = PROFILE_FILE):
        self.profile_path = profile_path
        self._data: Dict[str, str] = {}
        self._load()
    
    def _load(self):
        """Load profile data from file."""
        try:
            if os.path.exists(self.profile_path):
                with open(self.profile_path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
                logging.info(f"[PROFILE] Loaded {len(self._data)} fields from {self.profile_path}")
            else:
                self._data = {}
                logging.info("[PROFILE] No existing profile found, starting fresh")
        except Exception as e:
            logging.error(f"[PROFILE ERROR] Failed to load profile: {e}")
            self._data = {}
    
    def _save(self):
        """Save profile data to file."""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.profile_path), exist_ok=True)
            
            with open(self.profile_path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2, ensure_ascii=False)
            
            logging.info(f"[PROFILE] Saved {len(self._data)} fields to {self.profile_path}")
            return True
        except Exception as e:
            logging.error(f"[PROFILE ERROR] Failed to save profile: {e}")
            return False
    
    def _is_blocked(self, field_key: str) -> bool:
        """Check if a field key is blocked (sensitive data)."""
        field_lower = field_key.lower()
        return any(blocked in field_lower for blocked in BLOCKED_FIELDS)
    
    def _normalize_key(self, field_key: str) -> str:
        """Normalize field key for consistent storage."""
        return field_key.lower().strip().replace(" ", "_")
    
    def get(self, field_key: str) -> Optional[str]:
        """
        Get a field value from profile.
        
        Args:
            field_key: Field identifier (e.g., "email", "name")
        
        Returns:
            Field value or None if not found
        """
        normalized_key = self._normalize_key(field_key)
        
        # Never return blocked fields (even if somehow stored)
        if self._is_blocked(normalized_key):
            logging.warning(f"[PROFILE] Attempted to get blocked field: {field_key}")
            return None
        
        value = self._data.get(normalized_key)
        if value:
            logging.info(f"[PROFILE] Retrieved field: {field_key}")
        return value
    
    def set(self, field_key: str, value: str, force: bool = False) -> bool:
        """
        Set a field value in profile.
        
        Args:
            field_key: Field identifier
            value: Field value
            force: If True, bypass blocked field check (NOT RECOMMENDED)
        
        Returns:
            True if saved, False if blocked or error
        """
        normalized_key = self._normalize_key(field_key)
        
        # Block sensitive fields (unless forced - which should never happen)
        if not force and self._is_blocked(normalized_key):
            logging.warning(f"[PROFILE] Blocked attempt to store sensitive field: {field_key}")
            return False
        
        if not value or not value.strip():
            logging.warning(f"[PROFILE] Attempted to store empty value for: {field_key}")
            return False
        
        self._data[normalized_key] = value.strip()
        success = self._save()
        
        if success:
            logging.info(f"[PROFILE] Stored field: {field_key} (value length: {len(value)})")
        else:
            logging.error(f"[PROFILE] Failed to store field: {field_key}")
        
        return success
    
    def exists(self, field_key: str) -> bool:
        """
        Check if a field exists in profile.
        
        Args:
            field_key: Field identifier
        
        Returns:
            True if field exists and is not blocked
        """
        normalized_key = self._normalize_key(field_key)
        
        # Blocked fields never exist (even if somehow stored)
        if self._is_blocked(normalized_key):
            return False
        
        return normalized_key in self._data
    
    def delete(self, field_key: str) -> bool:
        """
        Delete a field from profile.
        
        Args:
            field_key: Field identifier
        
        Returns:
            True if deleted, False if not found or error
        """
        normalized_key = self._normalize_key(field_key)
        
        if normalized_key in self._data:
            del self._data[normalized_key]
            success = self._save()
            if success:
                logging.info(f"[PROFILE] Deleted field: {field_key}")
            return success
        
        return False
    
    def list_fields(self) -> Dict[str, str]:
        """
        List all stored fields (excluding blocked).
        
        Returns:
            Dictionary of field_key -> value (masked for sensitive data)
        """
        result = {}
        for key, value in self._data.items():
            if not self._is_blocked(key):
                # Mask value for logging (show first/last chars only)
                if len(value) > 4:
                    masked = value[0] + "*" * (len(value) - 2) + value[-1]
                else:
                    masked = "*" * len(value)
                result[key] = masked
        
        return result
    
    def clear(self) -> bool:
        """Clear all profile data."""
        self._data = {}
        success = self._save()
        if success:
            logging.info("[PROFILE] Cleared all profile data")
        return success


# Global instance
_profile_store = None

def get_profile_store() -> ProfileStore:
    """Get or create global ProfileStore instance."""
    global _profile_store
    if _profile_store is None:
        _profile_store = ProfileStore()
    return _profile_store

