"""
Smart Clipboard Manager - Save copy-paste time
"""

import logging
import pyperclip
from typing import List, Optional
import time

class SmartClipboardManager:
    """
    Support:
    - paste last copied
    - paste second copied
    - paste email
    
    Rules:
    - Text only
    - No permanent storage of sensitive data
    - Feature must be optional
    """
    
    def __init__(self, max_history: int = 10):
        self.clipboard_history: List[Dict] = []
        self.max_history = max_history
        self._last_clipboard_check = ""
        self._check_interval = 1.0  # Check clipboard every second
    
    def get_last_copied(self) -> Optional[str]:
        """Get last copied text"""
        if self.clipboard_history:
            return self.clipboard_history[0].get("text")
        return None
    
    def get_nth_copied(self, n: int) -> Optional[str]:
        """Get nth copied text (1 = last, 2 = second last, etc.)"""
        if 1 <= n <= len(self.clipboard_history):
            return self.clipboard_history[n - 1].get("text")
        return None
    
    def find_by_keyword(self, keyword: str) -> Optional[str]:
        """Find clipboard entry by keyword (e.g., 'email')"""
        keyword_lower = keyword.lower()
        
        for entry in self.clipboard_history:
            text = entry.get("text", "")
            if keyword_lower in text.lower():
                # Check if it looks like an email
                if keyword_lower == "email" and "@" in text and "." in text:
                    logging.info(f"[CLIPBOARD] Found email: {text[:50]}...")
                    return text
        
        return None
    
    def paste_last(self) -> bool:
        """Paste last copied text"""
        text = self.get_last_copied()
        if text:
            try:
                pyperclip.copy(text)
                import pyautogui
                pyautogui.hotkey("ctrl", "v")
                logging.info(f"[CLIPBOARD] Pasted last copied text ({len(text)} chars)")
                return True
            except Exception as e:
                logging.error(f"[CLIPBOARD] Paste failed: {e}")
                return False
        return False
    
    def paste_nth(self, n: int) -> bool:
        """Paste nth copied text"""
        text = self.get_nth_copied(n)
        if text:
            try:
                pyperclip.copy(text)
                import pyautogui
                pyautogui.hotkey("ctrl", "v")
                logging.info(f"[CLIPBOARD] Pasted {n}th copied text ({len(text)} chars)")
                return True
            except Exception as e:
                logging.error(f"[CLIPBOARD] Paste failed: {e}")
                return False
        return False
    
    def monitor_clipboard(self):
        """Monitor clipboard for new entries (call periodically)"""
        try:
            current = pyperclip.paste()
            if current and current != self._last_clipboard_check and current.strip():
                # New clipboard entry
                if not self.clipboard_history or self.clipboard_history[0].get("text") != current:
                    self.clipboard_history.insert(0, {
                        "text": current,
                        "timestamp": time.time()
                    })
                    # Keep max history
                    if len(self.clipboard_history) > self.max_history:
                        self.clipboard_history.pop()
                    logging.debug(f"[CLIPBOARD] New entry: {current[:50]}...")
                
                self._last_clipboard_check = current
        except Exception as e:
            logging.debug(f"[CLIPBOARD] Monitor error: {e}")

