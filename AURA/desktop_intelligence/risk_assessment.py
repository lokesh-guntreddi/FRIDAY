"""
Risk-Aware Execution
Protect user and system from dangerous actions
"""

import logging
from typing import Dict, Tuple
from enum import Enum

class RiskLevel(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class RiskAwareExecution:
    """
    Assess risk level of actions.
    
    Risk levels:
    - LOW: open app, type, play, pause
    - MEDIUM: overwrite file, send message
    - HIGH: delete files, terminal commands
    
    Rules:
    - HIGH risk → require user confirmation
    - LOW & MEDIUM → behave exactly as before
    - Never auto-execute HIGH risk silently
    """
    
    def __init__(self):
        self.risk_history = []
    
    def assess_risk(self, action: Dict) -> Tuple[RiskLevel, str]:
        """
        Assess risk level of an action.
        
        Args:
            action: Intent dict with type, action, target, etc.
        
        Returns:
            (risk_level, reason)
        """
        itype = action.get("type", "")
        action_name = action.get("action", "")
        command_lower = str(action).lower()
        
        # HIGH RISK actions
        high_risk_indicators = [
            "delete",
            "remove",
            "rm ",
            "terminal",
            "cmd",
            "powershell",
            "sudo",
            "format",
            "uninstall",
            "shutdown",
            "restart"
        ]
        
        if any(indicator in command_lower for indicator in high_risk_indicators):
            reason = f"High risk action detected: {itype}/{action_name}"
            logging.warning(f"[RISK] ⚠️ HIGH RISK: {reason}")
            self._record_risk(itype, RiskLevel.HIGH, reason)
            return RiskLevel.HIGH, reason
        
        # MEDIUM RISK actions
        medium_risk_indicators = [
            "send message",
            "send",
            "post",
            "publish",
            "overwrite",
            "replace file",
            "clear",
            "reset"
        ]
        
        if any(indicator in command_lower for indicator in medium_risk_indicators):
            reason = f"Medium risk action: {itype}/{action_name}"
            logging.info(f"[RISK] ⚠️ MEDIUM RISK: {reason}")
            self._record_risk(itype, RiskLevel.MEDIUM, reason)
            return RiskLevel.MEDIUM, reason
        
        # LOW RISK (default)
        reason = "Low risk action"
        logging.debug(f"[RISK] ✓ LOW RISK: {itype}/{action_name}")
        self._record_risk(itype, RiskLevel.LOW, reason)
        return RiskLevel.LOW, reason
    
    def requires_confirmation(self, action: Dict) -> Tuple[bool, str]:
        """
        Check if action requires user confirmation.
        
        Returns:
            (requires_confirmation, reason)
        """
        risk_level, reason = self.assess_risk(action)
        return risk_level == RiskLevel.HIGH, reason
    
    def _record_risk(self, action_type: str, risk_level: RiskLevel, reason: str):
        """Record risk assessment"""
        import time
        self.risk_history.append({
            "action_type": action_type,
            "risk_level": risk_level.value,
            "reason": reason,
            "timestamp": time.time()
        })
        # Keep last 50 risk assessments
        if len(self.risk_history) > 50:
            self.risk_history.pop(0)

