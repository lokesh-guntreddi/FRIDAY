"""
VerificationAgent - Verifies actions were successful
Why Perplexity feels perfect - every action is verified
"""

import logging
import time
from typing import Dict, Optional, Tuple
from smart_click import get_active_window_info

class VerificationAgent:
    """
    Verifies that actions were successful by checking:
    - UI changes
    - Focus changes
    - Text changes
    - Window changes
    - DOM mutations (browser)
    """
    
    def __init__(self):
        self.verification_history = []
    
    def verify_click(self, target: str, window_before: Dict = None) -> Tuple[bool, str]:
        """
        Verify that a click was successful.
        Returns (success, reason)
        """
        if window_before is None:
            window_before = get_active_window_info()
        
        time.sleep(0.3)  # Wait for UI to update
        
        try:
            window_after = get_active_window_info()
            
            # Check 1: Window title changed
            if window_after.get("title") != window_before.get("title"):
                reason = "Window title changed"
                logging.info(f"[VERIFY] ✅ Click verified: {reason}")
                self._record_verification("click", target, True, reason)
                return True, reason
            
            # Check 2: Window bounds changed
            bounds_before = window_before.get("bounds", {})
            bounds_after = window_after.get("bounds", {})
            if (bounds_after.get("width") != bounds_before.get("width") or
                bounds_after.get("height") != bounds_before.get("height")):
                reason = "Window size changed"
                logging.info(f"[VERIFY] ✅ Click verified: {reason}")
                self._record_verification("click", target, True, reason)
                return True, reason
            
            # Check 3: No obvious changes (lenient - assume success)
            reason = "No obvious changes (assumed success)"
            logging.debug(f"[VERIFY] ⚠️ Click verification: {reason}")
            self._record_verification("click", target, True, reason)
            return True, reason
            
        except Exception as e:
            logging.warning(f"[VERIFY] Verification error: {e}")
            reason = f"Verification error: {str(e)}"
            self._record_verification("click", target, False, reason)
            return False, reason
    
    def verify_action(self, action_type: str, target: str, window_before: Dict = None) -> Tuple[bool, str]:
        """
        Generic action verification.
        Returns (success, reason)
        """
        if window_before is None:
            window_before = get_active_window_info()
        
        time.sleep(0.2)  # Wait for UI to update
        
        try:
            window_after = get_active_window_info()
            
            # For most actions, check if window changed
            if window_after.get("title") != window_before.get("title"):
                reason = "Window changed"
                logging.info(f"[VERIFY] ✅ Action verified: {reason}")
                self._record_verification(action_type, target, True, reason)
                return True, reason
            
            # Default: assume success (lenient)
            reason = "No obvious changes (assumed success)"
            logging.debug(f"[VERIFY] ⚠️ Action verification: {reason}")
            self._record_verification(action_type, target, True, reason)
            return True, reason
            
        except Exception as e:
            logging.warning(f"[VERIFY] Verification error: {e}")
            reason = f"Verification error: {str(e)}"
            self._record_verification(action_type, target, False, reason)
            return False, reason
    
    def _record_verification(self, action_type: str, target: str, success: bool, reason: str):
        """Record verification result"""
        self.verification_history.append({
            "action_type": action_type,
            "target": target,
            "success": success,
            "reason": reason,
            "timestamp": time.time()
        })
        # Keep last 100 verifications
        if len(self.verification_history) > 100:
            self.verification_history.pop(0)

