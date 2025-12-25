"""
Desktop Intelligence Layer - OS-Level Automation Enhancements
Wraps existing functionality with desktop awareness
"""

from .active_window_intelligence import ActiveWindowIntelligence
from .input_router import SmartInputRouter
from .action_verification import ActionVerificationLayer
from .risk_assessment import RiskAwareExecution
from .cross_app_context import CrossAppContextMemory

__all__ = [
    "ActiveWindowIntelligence",
    "SmartInputRouter",
    "ActionVerificationLayer",
    "RiskAwareExecution",
    "CrossAppContextMemory",
]

