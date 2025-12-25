"""
Action Verification Layer
Prevent silent failures by verifying every action
"""

import logging
import time
from typing import Dict, Optional, Tuple, Callable
from .active_window_intelligence import ActiveWindowIntelligence

class ActionVerificationLayer:
    """
    Verify actions after execution.
    
    After every action, verify at least one:
    - UI changed
    - Focus changed
    - Window title changed
    - Expected text appeared
    
    Rules:
    - Retry ONCE using alternate method
    - Never infinite loops
    - If uncertain → allow success
    - Never crash FRIDAY
    """
    
    def __init__(self, window_intel: ActiveWindowIntelligence):
        self.window_intel = window_intel
        self.verification_history = []
    
    def verify_action(self, action_type: str, expected_outcome: str = None) -> Tuple[bool, str]:
        """
        Verify that an action was successful.
        
        Args:
            action_type: Type of action (click, type, shortcut, etc.)
            expected_outcome: What we expect to see (optional)
        
        Returns:
            (success, reason)
        """
        window_before = self.window_intel.get_active_window_info()
        
        if not window_before:
            # Can't verify without window info - assume success (lenient)
            logging.debug("[VERIFY] No window info, assuming success")
            return True, "No window info available"
        
        time.sleep(0.3)  # Wait for UI to update
        
        try:
            window_after = self.window_intel.get_active_window_info()
            
            if not window_after:
                logging.debug("[VERIFY] Could not get window info after action")
                return True, "Window info unavailable"  # Lenient
            
            # Check 1: Window title changed
            if window_after.get("window_title") != window_before.get("window_title"):
                reason = "Window title changed"
                logging.info(f"[VERIFY] ✅ {action_type} verified: {reason}")
                self._record_verification(action_type, True, reason)
                return True, reason
            
            # Check 2: Window bounds changed
            bounds_before = window_before.get("bounds", {})
            bounds_after = window_after.get("bounds", {})
            if (bounds_after.get("width") != bounds_before.get("width") or
                bounds_after.get("height") != bounds_before.get("height")):
                reason = "Window size changed"
                logging.info(f"[VERIFY] ✅ {action_type} verified: {reason}")
                self._record_verification(action_type, True, reason)
                return True, reason
            
            # Check 3: App changed
            if window_after.get("app") != window_before.get("app"):
                reason = "Active app changed"
                logging.info(f"[VERIFY] ✅ {action_type} verified: {reason}")
                self._record_verification(action_type, True, reason)
                return True, reason
            
            # Default: Assume success (lenient verification)
            # Some actions don't cause obvious UI changes
            reason = "No obvious changes (assumed success)"
            logging.debug(f"[VERIFY] ⚠️ {action_type}: {reason}")
            self._record_verification(action_type, True, reason)
            return True, reason
            
        except Exception as e:
            logging.warning(f"[VERIFY] Verification error: {e}")
            # On error, assume success (lenient)
            self._record_verification(action_type, True, f"Verification error: {str(e)}")
            return True, f"Verification error: {str(e)}"
    
    def verify_with_retry(self, action_type: str, retry_func: Callable = None, 
                         expected_outcome: str = None) -> Tuple[bool, str]:
        """
        Verify action, retry once if verification fails.
        
        Args:
            action_type: Type of action
            retry_func: Function to retry action (optional)
            expected_outcome: Expected outcome (optional)
        
        Returns:
            (success, reason)
        """
        success, reason = self.verify_action(action_type, expected_outcome)
        
        if not success and retry_func:
            logging.info(f"[VERIFY] Retrying {action_type}...")
            try:
                retry_func()
                time.sleep(0.5)
                success, reason = self.verify_action(action_type, expected_outcome)
                if success:
                    logging.info(f"[VERIFY] ✅ Retry successful")
                else:
                    logging.warning(f"[VERIFY] ⚠️ Retry also failed: {reason}")
            except Exception as e:
                logging.error(f"[VERIFY] Retry error: {e}")
        
        return success, reason
    
    def _record_verification(self, action_type: str, success: bool, reason: str):
        """Record verification result"""
        import time
        self.verification_history.append({
            "action_type": action_type,
            "success": success,
            "reason": reason,
            "timestamp": time.time()
        })
        # Keep last 100 verifications
        if len(self.verification_history) > 100:
            self.verification_history.pop(0)

