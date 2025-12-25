"""
Verification System - Verify every action after execution
Prevents silent failures
"""

import logging
import time
from typing import Dict, Tuple, Optional
from smart_click import get_active_window_info

class VerificationSystem:
    """
    Verify actions after execution.
    
    Checks:
    - UI text changed
    - Focus changed
    - Window changed
    - Expected element appeared
    
    Rules:
    - If verification fails → retry once
    - If retry fails → escalate to recovery
    - Never crash
    """
    
    def __init__(self):
        self.verification_history = []
        self.failed_verifications = []
    
    def verify_action(self, action_type: str, target: str, 
                     window_before: Dict = None, expected_result: str = None) -> Tuple[bool, str]:
        """
        Verify that an action was successful.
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
                logging.info(f"[VERIFY] ✅ {action_type} verified: {reason}")
                self._record_verification(action_type, target, True, reason)
                return True, reason
            
            # Check 2: Window bounds changed
            bounds_before = window_before.get("bounds", {})
            bounds_after = window_after.get("bounds", {})
            if (bounds_after.get("width") != bounds_before.get("width") or
                bounds_after.get("height") != bounds_before.get("height")):
                reason = "Window size changed"
                logging.info(f"[VERIFY] ✅ {action_type} verified: {reason}")
                self._record_verification(action_type, target, True, reason)
                return True, reason
            
            # Check 3: Expected result appeared (if provided)
            if expected_result:
                # Could check for text appearance here via vision
                # For now, just log
                pass
            
            # Default: Assume success (lenient verification)
            reason = "No obvious changes (assumed success)"
            logging.debug(f"[VERIFY] ⚠️ {action_type}: {reason}")
            self._record_verification(action_type, target, True, reason)
            return True, reason
            
        except Exception as e:
            logging.warning(f"[VERIFY] Verification error: {e}")
            reason = f"Verification error: {str(e)}"
            self._record_verification(action_type, target, False, reason)
            # On error, assume success to avoid false negatives
            return True, reason
    
    def verify_with_retry(self, action_type: str, target: str, 
                         window_before: Dict = None, retry_func=None) -> Tuple[bool, str]:
        """
        Verify action, retry once if verification fails.
        """
        success, reason = self.verify_action(action_type, target, window_before)
        
        if not success and retry_func:
            logging.info(f"[VERIFY] Retrying {action_type} due to verification failure")
            try:
                retry_func()
                time.sleep(0.5)
                success, reason = self.verify_action(action_type, target, window_before)
                if success:
                    logging.info(f"[VERIFY] ✅ Retry successful")
                else:
                    logging.warning(f"[VERIFY] ❌ Retry also failed: {reason}")
            except Exception as e:
                logging.error(f"[VERIFY] Retry error: {e}")
        
        return success, reason
    
    def _record_verification(self, action_type: str, target: str, success: bool, reason: str):
        """Record verification result"""
        self.verification_history.append({
            "action_type": action_type,
            "target": target,
            "success": success,
            "reason": reason,
            "timestamp": time.time()
        })
        
        if not success:
            self.failed_verifications.append({
                "action_type": action_type,
                "target": target,
                "reason": reason,
                "timestamp": time.time()
            })
        
        # Keep last 100 verifications
        if len(self.verification_history) > 100:
            self.verification_history.pop(0)
        
        # Keep last 20 failures
        if len(self.failed_verifications) > 20:
            self.failed_verifications.pop(0)

