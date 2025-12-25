"""
Desktop Productivity Layer - Universal Time-Saving Features
All features are optional wrappers that enhance existing functionality
"""

# Reuse existing desktop intelligence modules
from desktop_intelligence import (
    ActiveWindowIntelligence,
    SmartInputRouter,
    ActionVerificationLayer,
    RiskAwareExecution,
    CrossAppContextMemory
)

# New productivity features
from .instant_jump import InstantJump
from .smart_clipboard import SmartClipboardManager
from .contextual_shortcuts import ContextualShortcuts
from .repeat_action import RepeatLastAction
from .file_organizer import AutoFileOrganizer
from .quick_notes import QuickNotes
from .smart_search import SmartSearch
from .auto_resume import AutoResumeWork
from .window_manager_productivity import WindowManagerProductivity

__all__ = [
    "ActiveWindowIntelligence",
    "SmartInputRouter",
    "ActionVerificationLayer",
    "RiskAwareExecution",
    "CrossAppContextMemory",
    "InstantJump",
    "SmartClipboardManager",
    "ContextualShortcuts",
    "RepeatLastAction",
    "AutoFileOrganizer",
    "QuickNotes",
    "SmartSearch",
    "AutoResumeWork",
    "WindowManagerProductivity",
]

