"""
FRIDAY v3 Feature Modules
Perplexity-style features that ADD, WRAP, and EXTEND existing functionality
"""

from .global_context import GlobalContextMemory
from .task_continuation import TaskContinuation
from .goal_execution import GoalExecution
from .verification_system import VerificationSystem
from .recovery_system import RecoverySystem
from .background_watchers import BackgroundWatchers
from .simulation_mode import SimulationMode
from .safety_layer import SafetyLayer
from .learning_memory import LearningMemory
from .decision_fusion import DecisionFusion

__all__ = [
    "GlobalContextMemory",
    "TaskContinuation",
    "GoalExecution",
    "VerificationSystem",
    "RecoverySystem",
    "BackgroundWatchers",
    "SimulationMode",
    "SafetyLayer",
    "LearningMemory",
    "DecisionFusion",
]

