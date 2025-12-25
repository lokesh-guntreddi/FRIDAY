import re
import logging
from session import SESSION
try:
    from modern_gui import set_mode, set_status
except ImportError:
    from gui import set_mode, set_status
from agent import run_agent

"""
logic.py responsibility (AFTER FIX):

✔ Handle MODE switching only
✔ Route commands to agent.py
✔ NEVER speak directly
✔ NEVER execute desktop actions directly
✔ Keep SESSION, GUI, and runtime mode in sync
"""

VALID_MODES = {"hybrid", "desktop", "chat"}

def process_command(command: str) -> str:
    """
    Central logic router.
    Returns a STRING response (agent handles meaning).
    NEVER speaks directly.
    """

    command = command.strip().lower()
    logging.info(f"[LOGIC] Command received: {command}")

    # ---------------- MODE SWITCHING ----------------
    # Only check for mode switching if command contains "switch to" or "enter X mode" pattern
    # Don't match just "enter" alone (that's a keyboard shortcut)
    if "switch to" in command or ("enter" in command and any(mode in command for mode in VALID_MODES)):
        for mode in VALID_MODES:
            if mode in command:
                SESSION["mode"] = mode
                set_mode(mode.capitalize())
                return f"{mode.capitalize()} mode activated."

        # Only return "Unknown mode" if we detected a mode switch attempt
        if "switch to" in command or ("enter" in command and any(mode in command for mode in VALID_MODES)):
            return "Unknown mode."

    # ---------------- MODE-BASED ROUTING ----------------
    current_mode = SESSION.get("mode", "hybrid")

    # Desktop-only restriction
    if current_mode == "desktop":
        if command.startswith(("what is", "who is", "explain", "define")):
            return "Chat features are disabled in desktop mode."

    # Chat-only restriction
    if current_mode == "chat":
        if any(k in command for k in ["open", "create", "delete", "search", "play"]):
            return "Desktop actions are disabled in chat mode."

    # ---------------- DEFAULT: AGENT HANDOFF ----------------  
    try:
        set_status("processing")
        logging.info("[LOGIC] Routing command to agent...")
        print("[LOGIC] Routing command to agent...")
        result = run_agent(command)
        response = result if isinstance(result, str) and result else "Done."
        logging.info(f"[LOGIC] Agent returned response: {response}")
        print(f"[LOGIC] Agent returned response: {response}")
        return response
    except Exception as e:
        logging.error(f"Logic routing error: {e}")
        error_response = "An internal error occurred."
        logging.info(f"[LOGIC] Error response: {error_response}")
        print(f"[LOGIC] Error response: {error_response}")
        return error_response
    finally:
        # Status will be updated by main.py after response
        pass
