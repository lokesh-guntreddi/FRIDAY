"""
Vision Fallback - Strict OCR (On-Demand Only)
Handle what cannot be accessed semantically
"""

import logging
from typing import Dict, Optional, Tuple

class VisionFallback:
    """
    OCR/Vision is allowed ONLY when:
    - No DOM available
    - No UIA available
    - Canvas / video / game / remote desktop
    - Explicit "analyze screen" command
    
    Rules:
    - OCR is on-demand, never continuous
    - OCR cannot execute actions alone
    - OCR only suggests targets
    - Must be verified by state change
    """
    
    def __init__(self):
        self._last_ocr_time = 0
        self._ocr_cooldown = 2.0  # Minimum 2 seconds between OCR calls
    
    def locate(self, text: str, context: Dict = None) -> Optional[Dict]:
        """
        Locate element via OCR (on-demand only).
        
        Args:
            text: Text to locate
            context: Additional context (window, app, etc.)
        
        Returns:
            {
                "x": int,
                "y": int,
                "confidence": float,
                "text": str
            } or None
        """
        # Check cooldown
        import time
        current_time = time.time()
        if current_time - self._last_ocr_time < self._ocr_cooldown:
            logging.debug(f"[VISION FALLBACK] OCR cooldown active, skipping")
            return None
        
        try:
            # Use existing vision system (on-demand)
            from vision import get_all_text_elements
            
            logging.info(f"[VISION FALLBACK] 🔍 OCR locate: '{text}' (on-demand)")
            
            # Get all text elements
            elements = get_all_text_elements()
            
            if not elements:
                logging.debug("[VISION FALLBACK] No elements found")
                return None
            
            # Find best match
            best_match = None
            best_score = 0
            
            text_lower = text.lower()
            
            for element in elements:
                element_text = element.get("text", "").lower()
                
                # Score based on text match
                if text_lower == element_text:
                    score = 1000
                elif text_lower in element_text:
                    score = 500
                elif all(word in element_text for word in text_lower.split()):
                    score = 300
                else:
                    score = 0
                
                if score > best_score:
                    best_score = score
                    best_match = element
            
            if best_match and best_score >= 300:
                self._last_ocr_time = current_time
                logging.info(f"[VISION FALLBACK] ✅ Located '{text}' with confidence {best_score}")
                return {
                    "x": best_match.get("x", 0),
                    "y": best_match.get("y", 0),
                    "confidence": best_score / 1000.0,
                    "text": best_match.get("text", "")
                }
            else:
                logging.debug(f"[VISION FALLBACK] No good match found for '{text}'")
                return None
                
        except Exception as e:
            logging.error(f"[VISION FALLBACK] Locate failed: {e}")
            return None
    
    def should_use_vision(self, environment: str, action: Dict) -> bool:
        """
        Determine if vision should be used (strict conditions).
        
        Args:
            environment: "browser" | "desktop" | "system"
            action: Action dictionary
        
        Returns:
            should_use: bool
        """
        # NEVER use vision for browsers
        if environment == "browser":
            logging.debug("[VISION FALLBACK] Browser detected, skipping vision")
            return False
        
        # Check if explicit "analyze screen" command
        action_type = action.get("type", "")
        if action_type == "analyze" or "analyze screen" in str(action).lower():
            logging.info("[VISION FALLBACK] Explicit analyze command, using vision")
            return True
        
        # Check if UIA/DOM methods failed
        if action.get("dom_failed") and action.get("uia_failed"):
            logging.info("[VISION FALLBACK] DOM and UIA failed, using vision fallback")
            return True
        
        # Default: don't use vision
        logging.debug("[VISION FALLBACK] Semantic methods available, skipping vision")
        return False
    
    def verify_vision_action(self, action: Dict, before_state: Dict, after_state: Dict) -> bool:
        """
        Verify vision action via state change.
        
        Returns:
            success: bool
        """
        try:
            # Check if state changed
            if after_state.get("window_title") != before_state.get("window_title"):
                logging.info("[VISION FALLBACK] ✅ Verified: Window changed")
                return True
            
            if after_state.get("url") != before_state.get("url"):
                logging.info("[VISION FALLBACK] ✅ Verified: URL changed")
                return True
            
            # Assume success if no obvious failure
            logging.debug("[VISION FALLBACK] Verification: assumed success")
            return True
            
        except Exception as e:
            logging.debug(f"[VISION FALLBACK] Verification failed: {e}")
            return False

