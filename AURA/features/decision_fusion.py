"""
Multi-Modal Decision Fusion - Combine voice, vision, context, memory
Reduce unnecessary questions
"""

import logging
from typing import Dict, Optional
from .global_context import GlobalContextMemory
from .learning_memory import LearningMemory

class DecisionFusion:
    """
    Combine:
    - Voice intent
    - Vision data
    - Context state
    - Memory
    
    Example:
    Voice: "send"
    Vision: Send button visible
    Context: WhatsApp + contact active
    → Execute immediately
    """
    
    def __init__(self, context: GlobalContextMemory, memory: LearningMemory):
        self.context = context
        self.memory = memory
    
    def fuse_decision(self, voice_intent: Dict, vision_data: Dict = None) -> Dict:
        """
        Fuse multiple signals to make a decision.
        
        Returns:
            {
                "confidence": 0.0-1.0,
                "action": "execute" | "confirm" | "ask",
                "reason": str
            }
        """
        confidence = 0.5  # Base confidence
        reasons = []
        
        context = self.context.get_context()
        itype = voice_intent.get("type")
        
        # Signal 1: Context matching
        if itype == "click":
            target = voice_intent.get("target", "")
            # If context suggests we're in the right app
            if context.get("active_app"):
                confidence += 0.2
                reasons.append("Context matches")
            
            # If target is in memory (known contact/alias)
            if self.memory.resolve_alias(target):
                confidence += 0.2
                reasons.append("Target in memory")
        
        # Signal 2: Vision data
        if vision_data:
            if vision_data.get("element_found"):
                confidence += 0.3
                reasons.append("Element visible")
        
        # Signal 3: Context + Intent alignment
        if itype == "write" and context.get("active_mode") == "typing":
            confidence += 0.1
            reasons.append("Typing mode active")
        
        # Cap confidence at 1.0
        confidence = min(1.0, confidence)
        
        # Decision logic
        if confidence >= 0.8:
            action = "execute"
            reason = "High confidence: " + ", ".join(reasons)
        elif confidence >= 0.6:
            action = "confirm"
            reason = "Medium confidence: " + ", ".join(reasons)
        else:
            action = "ask"
            reason = "Low confidence: need clarification"
        
        logging.info(f"[FUSION] Decision: {action} (confidence: {confidence:.2f}, reasons: {', '.join(reasons)})")
        
        return {
            "confidence": confidence,
            "action": action,
            "reason": reason
        }
    
    def should_auto_execute(self, voice_intent: Dict, vision_data: Dict = None) -> bool:
        """Quick check: should we auto-execute without confirmation?"""
        decision = self.fuse_decision(voice_intent, vision_data)
        return decision["action"] == "execute" and decision["confidence"] >= 0.8

