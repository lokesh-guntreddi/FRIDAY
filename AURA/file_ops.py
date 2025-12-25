import os
import shutil
import json
import logging
import subprocess
from datetime import datetime
from session import HISTORY_FILE, save_history, load_history

history = load_history()

def log_action(action_type, details):
    global history
    history["actions"] = history.get("actions", [])[:history.get("index", -1) + 1]
    history["actions"].append({
        "type": action_type,
        "details": details,
        "timestamp": datetime.now().isoformat()
    })
    history["index"] = len(history["actions"]) - 1
    save_history(history)

def undo_last():
    global history
    if history.get("index", -1) < 0:
        return False
    action = history["actions"][history["index"]]
    try:
        if action["type"] == "create_folder":
            path = action["details"]["path"]
            if os.path.exists(path):
                shutil.rmtree(path)
        elif action["type"] == "create_file":
            path = action["details"]["path"]
            if os.path.exists(path):
                os.remove(path)
        # Add more undo types as needed
        history["index"] -= 1
        save_history(history)
        return True
    except Exception as e:
        logging.error(f"Undo error: {e}")
        return False

def redo_last():
    global history
    if history.get("index", -1) + 1 >= len(history.get("actions", [])):
        return False
    history["index"] += 1
    action = history["actions"][history["index"]]
    try:
        if action["type"] == "create_folder":
            create_folder(action["details"]["name"])
        elif action["type"] == "create_file":
            create_file(action["details"]["path"])
        # Add more redo types
        save_history(history)
        return True
    except Exception as e:
        logging.error(f"Redo error: {e}")
        return False

def create_folder(name: str):
    path = os.path.join(os.path.expanduser("~"), "Desktop", name)
    os.makedirs(path, exist_ok=True)
    log_action("create_folder", {"name": name, "path": path})

def create_file(path: str):
    full_path = os.path.join(os.path.expanduser("~"), "Desktop", path)
    open(full_path, "w").close()
    log_action("create_file", {"path": full_path})

def write_file(path: str, content: str):
    """
    Write content to a file. Supports both absolute and relative paths.
    If path contains folder separators, creates the folder structure if needed.
    
    Examples:
    - "notes.txt" -> ~/Desktop/notes.txt
    - "projects/notes.txt" -> ~/Desktop/projects/notes.txt
    - "C:/Users/.../file.txt" -> C:/Users/.../file.txt (absolute path)
    """
    import os
    
    # Check if it's an absolute path
    if os.path.isabs(path):
        full_path = path
    else:
        # Relative path - join with Desktop
        full_path = os.path.join(os.path.expanduser("~"), "Desktop", path)
    
    # Create directory structure if it doesn't exist
    directory = os.path.dirname(full_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)
        logging.info(f"[FILE_OPS] Created directory: {directory}")
    
    # Write content to file (append mode)
    with open(full_path, "a", encoding="utf-8") as f:
        f.write(content + "\n")
    
    log_action("write_file", {"path": full_path, "content": content})
    logging.info(f"[FILE_OPS] Wrote content to: {full_path}")

def delete_path(path: str):
    full_path = os.path.join(os.path.expanduser("~"), "Desktop", path)
    if os.path.exists(full_path):
        if os.path.isdir(full_path):
            shutil.rmtree(full_path)
        else:
            os.remove(full_path)
        log_action("delete", {"path": full_path})

def open_folder(name: str):
    """Open a folder in Windows File Explorer"""
    if not name or not name.strip():
        # If no name provided, open Desktop
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        os.startfile(desktop)
        return True
    
    name = name.strip()
    
    # Handle special folder names
    special_folders = {
        "desktop": os.path.join(os.path.expanduser("~"), "Desktop"),
        "documents": os.path.join(os.path.expanduser("~"), "Documents"),
        "downloads": os.path.join(os.path.expanduser("~"), "Downloads"),
        "pictures": os.path.join(os.path.expanduser("~"), "Pictures"),
        "videos": os.path.join(os.path.expanduser("~"), "Videos"),
        "music": os.path.join(os.path.expanduser("~"), "Music"),
    }
    
    # Check if it's a special folder name
    if name.lower() in special_folders:
        path = special_folders[name.lower()]
        if os.path.exists(path):
            os.startfile(path)
            log_action("open_folder", {"name": name, "path": path})
            return True
    
    # Try Desktop first (most common location)
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop", name)
    
    # Also check common locations
    common_paths = [
        desktop_path,
        os.path.join(os.path.expanduser("~"), name),
        os.path.join(os.path.expanduser("~"), "Documents", name),
        os.path.join(os.path.expanduser("~"), "Downloads", name),
        name  # Try as absolute path
    ]
    
    opened = False
    for path in common_paths:
        if os.path.exists(path) and os.path.isdir(path):
            try:
                # Use os.startfile on Windows (opens in default file manager)
                os.startfile(path)
                log_action("open_folder", {"name": name, "path": path})
                opened = True
                break
            except Exception as e:
                logging.error(f"Error opening folder {path}: {e}")
                continue
    
    if not opened:
        # If folder doesn't exist, try to open Desktop and let user navigate
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            os.startfile(desktop)
            logging.warning(f"Folder '{name}' not found, opened Desktop instead")
            return True
        except Exception as e:
            logging.error(f"Error opening Desktop: {e}")
            raise ValueError(f"Could not open folder '{name}'")
    
    return opened

def open_file(path: str):
    """
    Open a file with its default application.
    Supports both absolute and relative paths.
    If file doesn't exist, creates it first.
    """
    import os
    
    # Check if it's an absolute path
    if os.path.isabs(path):
        full_path = path
    else:
        # Relative path - join with Desktop
        full_path = os.path.join(os.path.expanduser("~"), "Desktop", path)
    
    # Also try as absolute path if different
    paths_to_try = [full_path]
    if path != full_path:
        paths_to_try.append(path)
    
    opened = False
    for file_path in paths_to_try:
        # If file doesn't exist, create it first
        if not os.path.exists(file_path):
            # Create directory structure if needed
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
                logging.info(f"[FILE_OPS] Created directory: {directory}")
            
            # Create empty file
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    pass  # Create empty file
                logging.info(f"[FILE_OPS] Created file: {file_path}")
            except Exception as e:
                logging.error(f"[FILE_OPS] Error creating file {file_path}: {e}")
                continue
        
        # Now try to open the file
        if os.path.exists(file_path) and os.path.isfile(file_path):
            try:
                os.startfile(file_path)
                log_action("open_file", {"path": file_path})
                opened = True
                logging.info(f"[FILE_OPS] Opened file: {file_path}")
                break
            except Exception as e:
                logging.error(f"[FILE_OPS] Error opening file {file_path}: {e}")
                continue
    
    if not opened:
        # If we couldn't open, at least we tried to create it
        logging.warning(f"[FILE_OPS] Could not open file '{path}', but may have created it")
        # Don't raise error - file might have been created
    
    return opened