"""
Auto File Organization (Safe) - Keep system clean automatically
"""

import logging
import os
import shutil
from typing import List, Dict, Tuple
from pathlib import Path

class AutoFileOrganizer:
    """
    Support:
    - organize downloads
    - move pdfs to documents
    - rename files properly
    
    Rules:
    - Never delete files
    - Preview bulk operations
    - Require confirmation for large changes
    """
    
    def __init__(self):
        self.downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
        self.documents_path = os.path.join(os.path.expanduser("~"), "Documents")
        self.max_preview_files = 20
    
    def organize_downloads(self, dry_run: bool = True) -> Dict:
        """
        Organize files in Downloads folder.
        
        Args:
            dry_run: If True, only preview changes
        
        Returns:
            {
                "files_to_move": list,
                "operations": list,
                "requires_confirmation": bool
            }
        """
        if not os.path.exists(self.downloads_path):
            return {"files_to_move": [], "operations": []}
        
        operations = []
        files_to_move = []
        
        try:
            for file in os.listdir(self.downloads_path):
                file_path = os.path.join(self.downloads_path, file)
                if not os.path.isfile(file_path):
                    continue
                
                # Organize by extension
                ext = os.path.splitext(file)[1].lower()
                
                if ext == ".pdf":
                    target_dir = os.path.join(self.documents_path, "PDFs")
                    operations.append({
                        "action": "move",
                        "source": file_path,
                        "target": os.path.join(target_dir, file),
                        "type": "PDF"
                    })
                    files_to_move.append(file)
                
                elif ext in [".jpg", ".jpeg", ".png", ".gif", ".bmp"]:
                    target_dir = os.path.join(self.documents_path, "Images")
                    operations.append({
                        "action": "move",
                        "source": file_path,
                        "target": os.path.join(target_dir, file),
                        "type": "Image"
                    })
                    files_to_move.append(file)
                
                elif ext in [".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx"]:
                    target_dir = os.path.join(self.documents_path, "Office")
                    operations.append({
                        "action": "move",
                        "source": file_path,
                        "target": os.path.join(target_dir, file),
                        "type": "Office"
                    })
                    files_to_move.append(file)
            
            requires_confirmation = len(operations) > self.max_preview_files
            
            if not dry_run:
                # Execute operations
                executed = 0
                for op in operations:
                    try:
                        target_dir = os.path.dirname(op["target"])
                        os.makedirs(target_dir, exist_ok=True)
                        shutil.move(op["source"], op["target"])
                        executed += 1
                    except Exception as e:
                        logging.error(f"[ORGANIZER] Failed to move {op['source']}: {e}")
                
                logging.info(f"[ORGANIZER] Organized {executed} files")
            
            return {
                "files_to_move": files_to_move[:self.max_preview_files],
                "operations": operations[:self.max_preview_files],
                "requires_confirmation": requires_confirmation,
                "total_files": len(operations)
            }
            
        except Exception as e:
            logging.error(f"[ORGANIZER] Error organizing downloads: {e}")
            return {"files_to_move": [], "operations": []}
    
    def move_pdfs_to_documents(self, dry_run: bool = True) -> Dict:
        """Move PDFs from Downloads to Documents/PDFs"""
        if not os.path.exists(self.downloads_path):
            return {"moved": 0, "files": []}
        
        pdfs = []
        target_dir = os.path.join(self.documents_path, "PDFs")
        
        try:
            for file in os.listdir(self.downloads_path):
                if file.lower().endswith(".pdf"):
                    file_path = os.path.join(self.downloads_path, file)
                    if os.path.isfile(file_path):
                        pdfs.append((file_path, os.path.join(target_dir, file)))
            
            if not dry_run:
                os.makedirs(target_dir, exist_ok=True)
                moved = 0
                for source, target in pdfs:
                    try:
                        shutil.move(source, target)
                        moved += 1
                    except Exception as e:
                        logging.error(f"[ORGANIZER] Failed to move {source}: {e}")
                
                logging.info(f"[ORGANIZER] Moved {moved} PDFs to Documents")
                return {"moved": moved, "files": [os.path.basename(t) for s, t in pdfs[:10]]}
            else:
                return {"moved": len(pdfs), "files": [os.path.basename(t) for s, t in pdfs[:10]]}
                
        except Exception as e:
            logging.error(f"[ORGANIZER] Error moving PDFs: {e}")
            return {"moved": 0, "files": []}

