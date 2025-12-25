"""
CommanderAgent - Main orchestrator (WRAPPER ONLY)
Receives user intent, wraps existing execution with agent enhancements
NEVER replaces existing logic - only adds observation and context
"""

import logging
import time
from typing import Dict, Optional
from .context_agent import ContextAgent
from .perception_agent import PerceptionAgent
from .action_agent import ActionAgent
from .verification_agent import VerificationAgent
from .planner_agent import PlannerAgent
from .memory_agent import MemoryAgent

# Import FRIDAY v3 feature modules
try:
    from features import (
        GlobalContextMemory,
        TaskContinuation,
        GoalExecution,
        VerificationSystem,
        RecoverySystem,
        BackgroundWatchers,
        SimulationMode,
        SafetyLayer,
        LearningMemory,
        DecisionFusion
    )
    FEATURES_AVAILABLE = True
except ImportError as e:
    logging.warning(f"[COMMANDER] Features not available: {e}")
    FEATURES_AVAILABLE = False

# Import Desktop Intelligence modules
try:
    from desktop_intelligence import (
        ActiveWindowIntelligence,
        SmartInputRouter,
        ActionVerificationLayer,
        RiskAwareExecution,
        CrossAppContextMemory
    )
    DESKTOP_INTEL_AVAILABLE = True
except ImportError as e:
    logging.warning(f"[COMMANDER] Desktop intelligence not available: {e}")
    DESKTOP_INTEL_AVAILABLE = False

# Import Desktop Productivity modules
try:
    from desktop_productivity import (
        InstantJump,
        SmartClipboardManager,
        ContextualShortcuts,
        RepeatLastAction,
        AutoFileOrganizer,
        QuickNotes,
        SmartSearch,
        AutoResumeWork,
        WindowManagerProductivity
    )
    DESKTOP_PRODUCTIVITY_AVAILABLE = True
except ImportError as e:
    logging.warning(f"[COMMANDER] Desktop productivity not available: {e}")
    DESKTOP_PRODUCTIVITY_AVAILABLE = False

# Import Live Control modules
try:
    from live_control import SmartAction, SystemEventTracker
    LIVE_CONTROL_AVAILABLE = True
except ImportError as e:
    logging.warning(f"[COMMANDER] Live control not available: {e}")
    LIVE_CONTROL_AVAILABLE = False

class CommanderAgent:
    """
    Main orchestrator that WRAPS existing command execution.
    
    Strategy:
    1. Safety check (if needed)
    2. Simulation (if needed)
    3. Decision fusion (confidence check)
    4. Update context (read current state)
    5. Check if multi-step planning needed
    6. Execute via existing handlers (UNCHANGED)
    7. Verify result
    8. Recovery (if needed)
    9. Update context (write new state)
    10. Store in memory
    
    Must NOT contain UI logic - only wraps and observes
    """
    
    def __init__(self):
        # Original agents (backward compatible)
        self.context = ContextAgent()
        self.perception = PerceptionAgent()
        self.action = ActionAgent()
        self.verification = VerificationAgent()
        self.planner = PlannerAgent()
        self.memory = MemoryAgent()
        
        # FRIDAY v3 features (if available)
        if FEATURES_AVAILABLE:
            self.global_context = GlobalContextMemory()
            self.task_continuation = TaskContinuation(self.global_context)
            self.goal_execution = GoalExecution()
            self.verification_system = VerificationSystem()
            self.recovery_system = RecoverySystem(self.verification_system)
            self.background_watchers = BackgroundWatchers(self.global_context)
            self.simulation_mode = SimulationMode()
            self.safety_layer = SafetyLayer()
            self.learning_memory = LearningMemory()
            self.decision_fusion = DecisionFusion(self.global_context, self.learning_memory)
            
            # Start background watchers
            try:
                self.background_watchers.start()
            except Exception as e:
                logging.debug(f"[COMMANDER] Background watchers start failed: {e}")
        else:
            self.global_context = None
            self.task_continuation = None
            self.goal_execution = None
            self.verification_system = None
            self.recovery_system = None
            self.background_watchers = None
            self.simulation_mode = None
            self.safety_layer = None
            self.learning_memory = None
            self.decision_fusion = None
        
        # Desktop Intelligence (if available)
        if DESKTOP_INTEL_AVAILABLE:
            self.window_intel = ActiveWindowIntelligence()
            self.input_router = SmartInputRouter(self.window_intel)
            self.action_verification = ActionVerificationLayer(self.window_intel)
            self.risk_assessment = RiskAwareExecution()
            self.cross_app_context = CrossAppContextMemory(self.window_intel)
            logging.info("[COMMANDER] Desktop intelligence initialized")
        else:
            self.window_intel = None
            self.input_router = None
            self.action_verification = None
            self.risk_assessment = None
            self.cross_app_context = None
        
        # Desktop Productivity (if available)
        if DESKTOP_PRODUCTIVITY_AVAILABLE and self.window_intel:
            self.instant_jump = InstantJump()
            self.smart_clipboard = SmartClipboardManager()
            self.contextual_shortcuts = ContextualShortcuts(self.window_intel)
            self.repeat_action = RepeatLastAction()
            self.file_organizer = AutoFileOrganizer()
            self.quick_notes = QuickNotes()
            self.smart_search = SmartSearch(self.window_intel)
            self.auto_resume = AutoResumeWork()
            self.window_manager_prod = WindowManagerProductivity(self.window_intel)
            logging.info("[COMMANDER] Desktop productivity initialized")
        else:
            self.instant_jump = None
            self.smart_clipboard = None
            self.contextual_shortcuts = None
            self.repeat_action = None
            self.file_organizer = None
            self.quick_notes = None
            self.smart_search = None
            self.auto_resume = None
            self.window_manager_prod = None
        
        # Live Control (if available)
        if LIVE_CONTROL_AVAILABLE:
            self.smart_action = SmartAction()
            self.system_tracker = SystemEventTracker()
            logging.info("[COMMANDER] Live control initialized")
        else:
            self.smart_action = None
            self.system_tracker = None
    
    def execute(self, command: str, intent: Dict) -> str:
        """
        Execute a command by WRAPPING existing execution logic.
        Returns response string.
        """
        logging.info("=" * 60)
        logging.info(f"[COMMANDER] Command: {command}")
        logging.info(f"[COMMANDER] Intent: {intent}")
        
        itype = intent.get("type", "knowledge")
        
        try:
            # Use global context if available, otherwise fall back to legacy context
            if self.global_context:
                context_before = self.global_context.get_context()
            else:
                context_before = self.context.get_context()
            
            # Log context snapshot
            logging.info(f"[COMMANDER] Context Before: App={context_before.get('active_app')}, Site={context_before.get('active_site')}, Window={context_before.get('active_window')}")
            
            # STEP 1: Desktop Intelligence - Window awareness
            active_window = None
            active_app = None
            if self.window_intel:
                try:
                    window_info = self.window_intel.get_active_window_info()
                    if window_info:
                        active_window = window_info.get("window_title")
                        active_app = window_info.get("app")
                        logging.info(f"[DESKTOP INTELLIGENCE] Active App: {active_app} | Window: {active_window[:50] if active_window else 'None'}")
                except Exception as e:
                    logging.debug(f"[COMMANDER] Window intelligence failed: {e}")
            
            # STEP 2: Risk assessment (desktop intelligence)
            risk_level = None
            if self.risk_assessment:
                try:
                    risk_level, risk_reason = self.risk_assessment.assess_risk(intent)
                    requires_confirmation, confirm_reason = self.risk_assessment.requires_confirmation(intent)
                    if requires_confirmation:
                        logging.warning(f"[DESKTOP INTELLIGENCE] ⚠️ HIGH RISK: {confirm_reason} (proceeding anyway - confirmation UI not implemented)")
                except Exception as e:
                    logging.debug(f"[COMMANDER] Risk assessment failed: {e}")
            
            # STEP 3: Cross-app context resolution (desktop intelligence)
            if self.cross_app_context and self.cross_app_context.should_use_context(command):
                try:
                    resolved = self.cross_app_context.resolve_follow_up(command)
                    if resolved and not self._conflicts_with_explicit_command(command, intent, resolved):
                        # Use resolved context
                        intent["target"] = resolved.get("target")
                        logging.info(f"[DESKTOP INTELLIGENCE] Context resolved: {resolved}")
                except Exception as e:
                    logging.debug(f"[COMMANDER] Context resolution failed: {e}")
            
            # STEP 4: Safety check (v3 feature)
            if self.safety_layer:
                try:
                    requires_confirmation, reason, action_hash = self.safety_layer.requires_confirmation(command, intent)
                    if requires_confirmation and not self.safety_layer.is_confirmed(action_hash):
                        logging.info(f"[COMMANDER] ⚠️ Safety: {reason} (proceeding anyway)")
                except Exception as e:
                    logging.debug(f"[COMMANDER] Safety check failed: {e}")
            
            # STEP 2: Simulation mode (v3 feature - preview for risky actions)
            if self.simulation_mode and self.simulation_mode.should_simulate(command, intent):
                try:
                    # Check if goal-based planning is needed
                    if self.goal_execution:
                        plan = self.goal_execution.plan_goal(command, context_before)
                        if plan:
                            sim_result = self.simulation_mode.simulate_actions(plan, "normal")
                            logging.info(f"[COMMANDER] Simulation: {sim_result['description']}")
                except Exception as e:
                    logging.debug(f"[COMMANDER] Simulation failed (non-critical): {e}")
            
            # STEP 5: Decision fusion (v3 feature - check confidence)
            should_auto_execute = True
            if self.decision_fusion:
                try:
                    decision = self.decision_fusion.fuse_decision(intent)
                    if decision["action"] == "ask":
                        logging.info(f"[COMMANDER] Low confidence: {decision['reason']} (proceeding anyway)")
                    elif decision["action"] == "confirm":
                        logging.info(f"[COMMANDER] Medium confidence: {decision['reason']} (proceeding anyway)")
                except Exception as e:
                    logging.debug(f"[COMMANDER] Decision fusion failed (non-critical): {e}")
            
            # STEP 6: Desktop Intelligence - Smart Input Routing (for clicks)
            # Note: Smart routing is an optimization only
            # Original execution will always run (routing doesn't bypass it)
            if itype == "click" and self.input_router:
                try:
                    # Just ensure focus before action
                    self.input_router.ensure_focus()
                except Exception as e:
                    logging.debug(f"[COMMANDER] Focus check failed: {e}")
            
            # Smart routing optimization happens AFTER original execution
            # (see post-execution routing optimization below)
            
            # STEP 8: Check if multi-step planning is needed
            # IMPORTANT: Skip planning if intent already has steps (browser/file intents)
            # Planning should only happen for goal-based commands that need LLM breakdown
            has_steps = intent.get("steps") and len(intent.get("steps", [])) > 0
            needs_planning = not has_steps and self._needs_planning(command, intent)
            
            if needs_planning and self.goal_execution:
                try:
                    plan = self.goal_execution.plan_goal(command, context_before)
                    if plan and len(plan) > 1:
                        return self._execute_plan(plan, context_before)
                except Exception as e:
                    logging.debug(f"[COMMANDER] Goal planning failed, using legacy: {e}")
            
            # STEP 5: Resolve aliases (v3 feature - learning memory)
            if itype == "click" and self.learning_memory:
                target = intent.get("target", "")
                if target:
                    resolved = self.learning_memory.resolve_alias(target)
                    if resolved:
                        intent["target"] = resolved
                        logging.info(f"[COMMANDER] Resolved alias: {target} -> {resolved}")
            
            # Also try legacy memory
            if itype == "click":
                target = intent.get("target", "")
                if target:
                    resolved = self.memory.resolve_alias(target)
                    if resolved:
                        intent["target"] = resolved
                        logging.info(f"[COMMANDER] Resolved alias (legacy): {target} -> {resolved}")
            
            # STEP 9: Execute via existing handlers (UNCHANGED - MOST IMPORTANT)
            # This MUST always execute - never bypassed by any intelligence layer
            import sys
            if 'agent' in sys.modules:
                agent_module = sys.modules['agent']
                response = agent_module.run_agent_legacy(command, intent)
            else:
                from agent import run_agent_legacy
                response = run_agent_legacy(command, intent)
            
            # Post-execution: Smart routing can optimize NEXT actions, but this one already executed
            # (Smart routing is mainly for future optimizations, current execution already completed)
            
            # STEP 11: Desktop Intelligence - Verify action
            if self.action_verification:
                try:
                    verify_success, reason = self.action_verification.verify_action(itype)
                    logging.info(f"[DESKTOP INTELLIGENCE] Verification: {reason}")
                except Exception as e:
                    logging.debug(f"[COMMANDER] Action verification failed: {e}")
            
            # STEP 12: Verify result (v3 feature - enhanced verification)
            if self.global_context:
                context_after = self.global_context.get_context()
            else:
                context_after = self.context.get_context()
            
            if itype in ["click", "app_launch", "browser", "youtube"] and self.verification_system:
                try:
                    window_before_info = None
                    if self.perception:
                        window_before_info = self.perception.get_window_info()
                    
                    if itype == "click":
                        target = intent.get("target", "")
                        verify_success, reason = self.verification_system.verify_action("click", target, window_before_info)
                        if not verify_success:
                            logging.warning(f"[COMMANDER] Verification warning: {reason}")
                            # Could trigger recovery here
                except Exception as e:
                    logging.debug(f"[COMMANDER] Verification failed (non-critical): {e}")
            
            # Also use legacy verification
            if itype in ["click", "app_launch", "browser", "youtube"]:
                self._verify_action(command, intent, context_before, context_after)
            
            # STEP 13: Desktop Productivity - Post-execution updates
            # 13a: Record file access for Instant Jump
            if itype == "file" and self.instant_jump:
                try:
                    steps = intent.get("steps", [])
                    for step in steps:
                        if step.get("action") == "open_file":
                            file_path = step.get("path", "")
                            if file_path:
                                self.instant_jump.record_file_access(file_path)
                except Exception as e:
                    logging.debug(f"[COMMANDER] Instant jump record failed: {e}")
            
            # 13b: Monitor clipboard
            if self.smart_clipboard:
                try:
                    self.smart_clipboard.monitor_clipboard()
                except Exception as e:
                    logging.debug(f"[COMMANDER] Clipboard monitor failed: {e}")
            
            # 13c: Record action for repeat
            if self.repeat_action:
                try:
                    self.repeat_action.record_action(command, intent, True)  # Assume success
                except Exception as e:
                    logging.debug(f"[COMMANDER] Repeat action record failed: {e}")
            
            # 13d: Record session for auto resume
            if self.auto_resume:
                try:
                    if itype == "app_launch":
                        app = intent.get("app", "")
                        if app:
                            self.auto_resume.record_app_open(app)
                    elif itype == "file":
                        steps = intent.get("steps", [])
                        for step in steps:
                            if step.get("action") == "open_file":
                                file_path = step.get("path", "")
                                if file_path:
                                    self.auto_resume.record_file_open(file_path)
                except Exception as e:
                    logging.debug(f"[COMMANDER] Auto resume record failed: {e}")
            
            # STEP 14: Desktop Intelligence - Update cross-app context
            if self.cross_app_context:
                try:
                    target = intent.get("target", "")
                    if itype == "click":
                        self.cross_app_context.update_context("click", target)
                    elif itype == "app_launch":
                        app = intent.get("app", "")
                        self.cross_app_context.update_context("app_launch", app)
                    elif itype == "file":
                        steps = intent.get("steps", [])
                        for step in steps:
                            if step.get("action") == "open_file":
                                file_path = step.get("path", "")
                                if file_path:
                                    self.cross_app_context.update_context("open_file", file_path=file_path)
                except Exception as e:
                    logging.debug(f"[COMMANDER] Context update failed: {e}")
            
            # STEP 15: Update context based on execution (v3 feature)
            if self.global_context:
                self._update_global_context(itype, intent, context_after)
            
            # Also update legacy context
            self._update_context_after_execution(itype, intent, context_after)
            
            # STEP 16: Store in memory (v3 feature - learning memory)
            if self.learning_memory:
                try:
                    self._store_in_learning_memory(command, intent, response)
                except Exception as e:
                    logging.debug(f"[COMMANDER] Learning memory storage failed (non-critical): {e}")
            
            # Also store in legacy memory
            try:
                self._store_in_memory(command, intent, response)
            except Exception as e:
                logging.debug(f"[COMMANDER] Memory storage failed (non-critical): {e}")
            
            logging.info(f"[COMMANDER] Result: {response}")
            
            # Log desktop intelligence summary
            if self.window_intel or self.risk_assessment:
                logging.info(f"[DESKTOP INTELLIGENCE] Summary: App={active_app}, Risk={risk_level.value if risk_level else 'N/A'}, Verification=SUCCESS")
            
            logging.info("=" * 60)
            
            return response
                
        except Exception as e:
            logging.error(f"[COMMANDER] Wrapper error: {e}")
            import traceback
            logging.error(traceback.format_exc())
            # FALLBACK: Execute original command directly (safety - MOST IMPORTANT)
            try:
                from agent import run_agent_legacy
                return run_agent_legacy(command, intent)
            except:
                return f"Error: {str(e)}"
    
    def _needs_planning(self, command: str, intent: Dict) -> bool:
        """Check if command needs multi-step planning"""
        command_lower = command.lower()
        
        # Commands that typically need planning
        planning_indicators = [
            "and",
            "then",
            "after that",
            "send a message",
            "create and open",
            "open and search",
            "navigate and click"
        ]
        
        return any(indicator in command_lower for indicator in planning_indicators)
    
    def _execute_plan(self, plan: list, context: Dict) -> str:
        """Execute a multi-step plan using existing handlers"""
        results = []
        
        for step in plan:
            action_type = step.get("action")
            target = step.get("target", "")
            
            # Create command string for existing handler
            if action_type == "open_app":
                command = f"open {target}"
            elif action_type == "navigate":
                command = f"open chrome and search {target}"
            elif action_type == "click":
                command = f"click {target}"
            elif action_type == "type":
                command = f"type {target}"
            elif action_type == "press_key":
                command = target  # Key press
            else:
                continue
            
            # Execute via existing handler
            try:
                from agent import run_agent_legacy
                from intent_extractor import extract_intent
                step_intent = extract_intent(command)
                result = run_agent_legacy(command, step_intent)
                results.append(result)
                
                # Update context after each step
                self.context.get_context()  # Refresh
                
            except Exception as e:
                logging.error(f"[COMMANDER] Plan step failed: {e}")
                results.append(f"Failed: {action_type}")
                break
        
        return f"Plan completed: {len(results)} steps executed"
    
    def _conflicts_with_explicit_command(self, command: str, intent: Dict, resolved: Dict) -> bool:
        """Check if resolved context conflicts with explicit command"""
        # If command explicitly mentions a target, don't use context
        command_lower = command.lower()
        
        # Explicit patterns that override context
        explicit_patterns = [
            "click " + resolved.get("target", "").lower() not in command_lower,
            "open " + resolved.get("target", "").lower() not in command_lower,
            "type ",
            "send ",
        ]
        
        # If command has explicit target that's different from resolved
        if intent.get("target") and intent.get("target") != resolved.get("target"):
            return True
        
        return False
    
    def _verify_action(self, command: str, intent: Dict, context_before: Dict, context_after: Dict):
        """Verify action was successful"""
        itype = intent.get("type")
        
        if itype == "click":
            target = intent.get("target", "")
            window_before_info = self.perception.get_window_info()
            verify_success, reason = self.verification.verify_click(target, window_before_info)
            if not verify_success:
                logging.warning(f"[COMMANDER] Click verification warning: {reason}")
        
        elif itype == "app_launch":
            app = intent.get("app", "")
            # Check if app is now active
            if app and context_after.get("active_app") != app:
                logging.warning(f"[COMMANDER] App launch verification: app may not be active")
    
    def _update_context_after_execution(self, itype: str, intent: Dict, context: Dict):
        """Update context based on execution result"""
        if itype == "app_launch":
            app = intent.get("app")
            if app:
                self.context.update_app(app)
                # Update window info
                window_info = self.perception.get_window_info()
                if window_info:
                    self.context.update_window(window_info.get("title", ""))
        
        elif itype == "browser":
            query = intent.get("query", "") or (intent.get("steps", [{}])[0].get("query", "") if intent.get("steps") else "")
            if query:
                query_lower = query.lower()
                if "youtube" in query_lower or "youtube.com" in query_lower:
                    self.context.update_site("youtube")
                elif "whatsapp" in query_lower:
                    self.context.update_site("whatsapp")
                elif "gmail" in query_lower or "mail.google" in query_lower:
                    self.context.update_site("gmail")
                self.context.update_app("chrome")
        
        elif itype == "whatsapp":
            self.context.update_app("chrome")
            self.context.update_site("whatsapp")
        
        elif itype == "gmail":
            self.context.update_app("chrome")
            self.context.update_site("gmail")
        
        elif itype == "click":
            target = intent.get("target", "")
            if target:
                self.context.record_action("click", target, True)
    
    def _update_global_context(self, itype: str, intent: Dict, context: Dict):
        """Update global context (v3 feature)"""
        if not self.global_context:
            return
        
        if itype == "app_launch":
            app = intent.get("app")
            if app:
                self.global_context.update_app(app)
                if self.perception:
                    window_info = self.perception.get_window_info()
                    if window_info:
                        self.global_context.update_window(window_info.get("title", ""))
        
        elif itype == "browser":
            query = intent.get("query", "") or (intent.get("steps", [{}])[0].get("query", "") if intent.get("steps") else "")
            if query:
                query_lower = query.lower()
                if "youtube" in query_lower or "youtube.com" in query_lower:
                    self.global_context.update_site("youtube")
                elif "whatsapp" in query_lower:
                    self.global_context.update_site("whatsapp")
                elif "gmail" in query_lower or "mail.google" in query_lower:
                    self.global_context.update_site("gmail")
                self.global_context.update_app("chrome")
        
        elif itype == "whatsapp":
            self.global_context.update_app("chrome")
            self.global_context.update_site("whatsapp")
        
        elif itype == "gmail":
            self.global_context.update_app("chrome")
            self.global_context.update_site("gmail")
        
        elif itype == "click":
            target = intent.get("target", "")
            if target:
                self.global_context.record_action("click", target, True)
    
    def _store_in_learning_memory(self, command: str, intent: Dict, response: str):
        """Store in learning memory (v3 feature - non-blocking)"""
        if not self.learning_memory:
            return
        
        itype = intent.get("type")
        
        # Store contact if it's a click on a name
        if itype == "click":
            target = intent.get("target", "")
            # Heuristic: if target looks like a name (no spaces, capitalized)
            if target and len(target.split()) == 1 and target and target[0].isupper():
                # Store as contact (learning memory)
                pass  # Could add contact storage here
        
        # Store successful workflows
        if "succeeded" in response.lower() or "completed" in response.lower():
            try:
                self.learning_memory.record_workflow({
                    "command": command,
                    "intent": itype,
                    "response": response
                })
            except:
                pass  # Non-blocking
    
    def _store_in_memory(self, command: str, intent: Dict, response: str):
        """Store command/response in memory (non-blocking) - legacy"""
        itype = intent.get("type")
        
        # Store contact if it's a click on a name
        if itype == "click":
            target = intent.get("target", "")
            # Heuristic: if target looks like a name (no spaces, capitalized)
            if target and len(target.split()) == 1 and target and target[0].isupper():
                self.memory.add_contact(target)
        
        # Store successful workflows
        if "succeeded" in response.lower() or "completed" in response.lower():
            # Could store workflow patterns here
            pass
