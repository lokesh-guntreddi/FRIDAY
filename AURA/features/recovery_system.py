"""
Failure Recovery System - Automatically switch strategy on failure
"""

import logging
from typing import Dict, Callable, Optional, Tuple
from .verification_system import VerificationSystem

class RecoverySystem:
    """
    Automatically switch strategy on failure.
    
    Example:
    - Vision click fails → Try UI Automation → Try keyboard shortcut → Ask user
    
    Recovery must be:
    - Automatic
    - Bounded (no infinite retries)
    - Logged
    """
    
    def __init__(self, verification: VerificationSystem):
        self.verification = verification
        self.recovery_history = []
        self.max_recovery_attempts = 3
    
    def recover_click(self, target: str, failed_method: str, 
                     recovery_strategies: Dict[str, Callable]) -> Tuple[bool, str]:
        """
        Try alternative strategies for clicking.
        
        Args:
            target: Element to click
            failed_method: Method that failed (e.g., "vision", "uia", "dom")
            recovery_strategies: Dict of strategy_name -> function
        
        Returns:
            (success, final_method)
        """
        logging.info(f"[RECOVERY] Attempting recovery for click: {target} (failed: {failed_method})")
        
        # Try each recovery strategy
        for strategy_name, strategy_func in recovery_strategies.items():
            if strategy_name == failed_method:
                continue  # Skip the method that already failed
            
            try:
                logging.info(f"[RECOVERY] Trying {strategy_name}...")
                success = strategy_func(target)
                
                if success:
                    # Verify the recovery attempt
                    verify_success, reason = self.verification.verify_action("click", target)
                    
                    if verify_success:
                        logging.info(f"[RECOVERY] ✅ Recovery successful with {strategy_name}")
                        self._record_recovery("click", target, failed_method, strategy_name, True)
                        return True, strategy_name
                    else:
                        logging.warning(f"[RECOVERY] ⚠️ {strategy_name} executed but verification failed")
                
            except Exception as e:
                logging.error(f"[RECOVERY] {strategy_name} error: {e}")
                continue
        
        logging.warning(f"[RECOVERY] ❌ All recovery strategies failed for: {target}")
        self._record_recovery("click", target, failed_method, "none", False)
        return False, "all_failed"
    
    def recover_action(self, action_type: str, target: str, failed_method: str,
                      recovery_strategies: Dict[str, Callable]) -> Tuple[bool, str]:
        """Generic action recovery"""
        logging.info(f"[RECOVERY] Attempting recovery for {action_type}: {target} (failed: {failed_method})")
        
        attempts = 0
        for strategy_name, strategy_func in recovery_strategies.items():
            if strategy_name == failed_method or attempts >= self.max_recovery_attempts:
                continue
            
            try:
                logging.info(f"[RECOVERY] Trying {strategy_name}...")
                success = strategy_func(target)
                
                if success:
                    verify_success, reason = self.verification.verify_action(action_type, target)
                    if verify_success:
                        logging.info(f"[RECOVERY] ✅ Recovery successful with {strategy_name}")
                        self._record_recovery(action_type, target, failed_method, strategy_name, True)
                        return True, strategy_name
                
                attempts += 1
                
            except Exception as e:
                logging.error(f"[RECOVERY] {strategy_name} error: {e}")
                attempts += 1
                continue
        
        logging.warning(f"[RECOVERY] ❌ All recovery strategies failed for {action_type}: {target}")
        self._record_recovery(action_type, target, failed_method, "none", False)
        return False, "all_failed"
    
    def _record_recovery(self, action_type: str, target: str, failed_method: str, 
                        recovered_method: str, success: bool):
        """Record recovery attempt"""
        import time
        self.recovery_history.append({
            "action_type": action_type,
            "target": target,
            "failed_method": failed_method,
            "recovered_method": recovered_method,
            "success": success,
            "timestamp": time.time()
        })
        
        # Keep last 50 recoveries
        if len(self.recovery_history) > 50:
            self.recovery_history.pop(0)

