"""
Instant App & File Jump - Eliminate navigation time
"""

import logging
import os
import time
from typing import Dict, Optional
from pathlib import Path

class InstantJump:
    """
    Support:
    - open last file
    - open recent pdf
    - open downloads
    - open yesterday file
    
    Rules:
    - Resolve target first
    - If resolution fails → fallback to old behavior
    """
    
    def __init__(self):
        self.history = {
            "last_file": None,
            "last_pdf": None,
            "recent_files": [],
            "yesterday_files": []
        }
        self.downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
    
    def resolve_target(self, target: str) -> Optional[str]:
        """
        Resolve target like "last file", "recent pdf", "downloads", "yesterday file"
        
        Returns:
            Resolved file path or None
        """
        target_lower = target.lower()
        
        # "last file"
        if "last file" in target_lower or target_lower == "last":
            if self.history["last_file"] and os.path.exists(self.history["last_file"]):
                logging.info(f"[JUMP] Resolved 'last file' → {self.history['last_file']}")
                return self.history["last_file"]
        
        # "recent pdf" or "last pdf"
        if "pdf" in target_lower:
            if self.history["last_pdf"] and os.path.exists(self.history["last_pdf"]):
                logging.info(f"[JUMP] Resolved 'recent pdf' → {self.history['last_pdf']}")
                return self.history["last_pdf"]
            
            # Find most recent PDF in downloads
            pdf_path = self._find_recent_pdf()
            if pdf_path:
                return pdf_path
        
        # "downloads"
        if "download" in target_lower:
            if os.path.exists(self.downloads_path):
                logging.info(f"[JUMP] Resolved 'downloads' → {self.downloads_path}")
                return self.downloads_path
        
        # "yesterday file"
        if "yesterday" in target_lower:
            yesterday_file = self._find_yesterday_file()
            if yesterday_file:
                logging.info(f"[JUMP] Resolved 'yesterday file' → {yesterday_file}")
                return yesterday_file
        
        return None
    
    def record_file_access(self, file_path: str):
        """Record file access in history"""
        if not file_path or not os.path.exists(file_path):
            return
        
        self.history["last_file"] = file_path
        
        # If it's a PDF, record it
        if file_path.lower().endswith(".pdf"):
            self.history["last_pdf"] = file_path
        
        # Add to recent files (keep last 20)
        if file_path not in self.history["recent_files"]:
            self.history["recent_files"].insert(0, file_path)
            if len(self.history["recent_files"]) > 20:
                self.history["recent_files"].pop()
        
        logging.debug(f"[JUMP] Recorded file access: {file_path}")
    
    def _find_recent_pdf(self) -> Optional[str]:
        """Find most recent PDF in downloads"""
        try:
            if not os.path.exists(self.downloads_path):
                return None
            
            pdfs = []
            for file in os.listdir(self.downloads_path):
                if file.lower().endswith(".pdf"):
                    file_path = os.path.join(self.downloads_path, file)
                    if os.path.isfile(file_path):
                        mtime = os.path.getmtime(file_path)
                        pdfs.append((mtime, file_path))
            
            if pdfs:
                # Sort by modification time (most recent first)
                pdfs.sort(reverse=True)
                return pdfs[0][1]
        except Exception as e:
            logging.debug(f"[JUMP] Error finding recent PDF: {e}")
        
        return None
    
    def _find_yesterday_file(self) -> Optional[str]:
        """Find file modified yesterday"""
        try:
            if not os.path.exists(self.downloads_path):
                return None
            
            yesterday_start = time.time() - 24 * 3600
            yesterday_end = time.time() - 12 * 3600  # 12 hours ago to 24 hours ago
            
            for file in os.listdir(self.downloads_path):
                file_path = os.path.join(self.downloads_path, file)
                if os.path.isfile(file_path):
                    mtime = os.path.getmtime(file_path)
                    if yesterday_start <= mtime <= yesterday_end:
                        return file_path
        except Exception as e:
            logging.debug(f"[JUMP] Error finding yesterday file: {e}")
        
        return None

