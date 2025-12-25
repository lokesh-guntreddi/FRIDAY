import logging
from shortcuts import run_shortcut as execute_shortcut, get_available_shortcuts, is_shortcut_available

def run_shortcut(name: str, safe: bool = True):
    """
    Execute a keyboard shortcut.
    This is a wrapper around shortcuts.run_shortcut for backward compatibility.
    
    Args:
        name: Shortcut name
        safe: Enable failsafe protection
    
    Returns:
        bool: True if successful
    """
    return execute_shortcut(name, safe)
