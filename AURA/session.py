import os
import json

SESSION = {
    "app": None,
    "site": None,
    "mode": "hybrid"
}

# History file for undo/redo operations
HISTORY_FILE = os.path.join(os.path.expanduser("~"), "Desktop", ".friday_history.json")

def load_history():
    """Load action history from file"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"actions": [], "index": -1}

def save_history(history):
    """Save action history to file"""
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"[SESSION ERROR] Failed to save history: {e}")
