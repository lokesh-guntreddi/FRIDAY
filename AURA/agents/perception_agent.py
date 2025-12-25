"""
PerceptionAgent - Vision and OCR extraction
EYES ONLY - No clicking, no actions, only perception
"""

import logging
from typing import List, Dict, Optional
from vision import capture_screen, encode_image, get_all_text_elements, analyze_screen
from smart_click import get_active_window_info, get_dpi_scale_factor

class PerceptionAgent:
    """
    Handles all perception tasks:
    - Screenshot capture
    - OCR / vision extraction
    - Anchor detection
    - Window detection
    - Element location
    
    MUST NOT click or act - only describe reality
    """
    
    def __init__(self):
        self.last_screenshot = None
        self.last_elements = []
    
    def capture_screenshot(self) -> Optional[str]:
        """Capture current screen"""
        try:
            path = capture_screen()
            self.last_screenshot = path
            logging.info(f"[PERCEPTION] Screenshot captured: {path}")
            return path
        except Exception as e:
            logging.error(f"[PERCEPTION] Screenshot failed: {e}")
            return None
    
    def get_window_info(self) -> Dict:
        """Get active window information"""
        try:
            info = get_active_window_info()
            logging.debug(f"[PERCEPTION] Window: {info.get('title')}, Browser: {info.get('is_browser')}")
            return info
        except Exception as e:
            logging.error(f"[PERCEPTION] Window detection failed: {e}")
            return {"title": "Unknown", "is_browser": False}
    
    def get_screen_info(self) -> Dict:
        """Get screen resolution and DPI"""
        try:
            import pyautogui
            width, height = pyautogui.size()
            scale = get_dpi_scale_factor()
            return {
                "width": width,
                "height": height,
                "dpi_scale": scale
            }
        except Exception as e:
            logging.error(f"[PERCEPTION] Screen info failed: {e}")
            return {"width": 1920, "height": 1080, "dpi_scale": 1.0}
    
    def extract_text_elements(self) -> List[Dict]:
        """
        Extract all clickable text elements from screen.
        Returns list of {text, x, y} dicts.
        """
        try:
            elements = get_all_text_elements()
            self.last_elements = elements
            logging.info(f"[PERCEPTION] Extracted {len(elements)} text elements")
            return elements
        except Exception as e:
            logging.error(f"[PERCEPTION] Element extraction failed: {e}")
            return []
    
    def find_element(self, target_text: str) -> Optional[Dict]:
        """
        Find a specific element by text.
        Returns {text, x, y, confidence} or None.
        """
        elements = self.extract_text_elements()
        if not elements:
            return None
        
        target_normalized = target_text.lower().strip()
        target_words = target_normalized.split()
        
        best_match = None
        best_score = -1
        
        for elem in elements:
            if not isinstance(elem, dict):
                continue
            
            text = elem.get("text", "").lower().strip()
            x = elem.get("x")
            y = elem.get("y")
            
            if not text or x is None or y is None:
                continue
            
            # Calculate match score
            score = 0
            if text == target_normalized:
                score = 10000
            elif target_normalized in text:
                import re
                pattern = r'\b' + re.escape(target_normalized) + r'\b'
                if re.search(pattern, text):
                    score = 5000
                else:
                    score = 2000
            elif all(word in text for word in target_words):
                score = 1000 + len(target_words) * 100
                # Penalty for extra words
                candidate_words = text.split()
                extra_words = [w for w in candidate_words if w not in target_words]
                if extra_words:
                    score -= len(extra_words) * 200
                    if score < 0:
                        score = 0
            
            if score > best_score:
                best_score = score
                best_match = {
                    "text": elem.get("text", ""),
                    "x": x,
                    "y": y,
                    "score": score,
                    "confidence": min(0.95, 0.6 + (score / 10000.0) * 0.35)
                }
        
        if best_match and best_score >= 1000:
            logging.info(f"[PERCEPTION] Found element: '{best_match['text']}' at ({best_match['x']}, {best_match['y']})")
            return best_match
        
        logging.warning(f"[PERCEPTION] Element not found: {target_text}")
        return None
    
    def analyze_screen(self, task: str = "Analyze the screen and suggest safe UI actions if any issues are visible.") -> List[Dict]:
        """
        Analyze screen and return suggested actions.
        Returns list of action dicts.
        """
        try:
            actions = analyze_screen(task)
            logging.info(f"[PERCEPTION] Screen analysis returned {len(actions)} actions")
            return actions
        except Exception as e:
            logging.error(f"[PERCEPTION] Screen analysis failed: {e}")
            return []
    
    def get_anchors(self, limit: int = 10) -> List[Dict]:
        """Get anchor elements for relative positioning"""
        elements = self.extract_text_elements()
        return elements[:limit] if elements else []

