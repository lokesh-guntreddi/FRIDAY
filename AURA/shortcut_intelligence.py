"""
Shortcut Intelligence Module
Uses LLM to intelligently determine which shortcut to execute based on natural language.
"""

import logging
import json
from ai_chat import ask_general
from shortcuts import SHORTCUTS, run_shortcut

SHORTCUT_INTELLIGENCE_PROMPT = """
You are a shortcut intelligence system. Map natural language commands to keyboard shortcuts.

Available shortcuts: copy, paste, cut, undo, redo, select_all, minimize_all, minimize, maximize, restore, 
new_tab, close_tab, address_bar, reload, back, forward, save, open, new, play_pause, volume_up, volume_down, mute, tab, enter, escape

Return ONLY valid JSON. No explanations. No markdown.

Schema:
{
  "shortcut": "shortcut_name",
  "confidence": 0.0-1.0
}

Examples:

User: copy this text
Output: {"shortcut": "copy", "confidence": 0.95}

User: paste it
Output: {"shortcut": "paste", "confidence": 0.95}

User: undo that
Output: {"shortcut": "undo", "confidence": 0.9}

User: minimize all windows
Output: {"shortcut": "minimize_all", "confidence": 0.95}

User: maximize this window
Output: {"shortcut": "maximize", "confidence": 0.9}

User: open a new tab
Output: {"shortcut": "new_tab", "confidence": 0.95}

User: close this tab
Output: {"shortcut": "close_tab", "confidence": 0.95}

User: save the file
Output: {"shortcut": "save", "confidence": 0.9}

If the command doesn't clearly map to a shortcut, return:
{"shortcut": null, "confidence": 0.0}
"""

def intelligently_execute_shortcut(command: str) -> dict:
    """
    Use LLM to intelligently determine and execute the appropriate shortcut.
    
    Args:
        command: Natural language command (e.g., "copy this", "minimize all windows")
    
    Returns:
        dict: {
            "success": bool,
            "shortcut": str or None,
            "message": str,
            "confidence": float
        }
    """
    try:
        # Get LLM suggestion
        prompt = SHORTCUT_INTELLIGENCE_PROMPT + f"\n\nUser: {command}\nOutput:"
        raw_response = ask_general(prompt)
        
        # Parse response
        raw_response = raw_response.strip()
        
        # Extract JSON
        start = raw_response.find("{")
        end = raw_response.rfind("}") + 1
        if start == -1 or end == 0:
            return {
                "success": False,
                "shortcut": None,
                "message": "Could not parse shortcut suggestion",
                "confidence": 0.0
            }
        
        suggestion = json.loads(raw_response[start:end])
        shortcut_name = suggestion.get("shortcut")
        confidence = suggestion.get("confidence", 0.0)
        
        # Validate shortcut exists
        if not shortcut_name or shortcut_name not in SHORTCUTS:
            return {
                "success": False,
                "shortcut": shortcut_name,
                "message": f"Shortcut '{shortcut_name}' not available",
                "confidence": confidence
            }
        
        # Check confidence threshold
        if confidence < 0.7:
            return {
                "success": False,
                "shortcut": shortcut_name,
                "message": f"Low confidence ({confidence:.2f}) for shortcut '{shortcut_name}'",
                "confidence": confidence
            }
        
        # Execute shortcut
        success = run_shortcut(shortcut_name, safe=True)
        
        return {
            "success": success,
            "shortcut": shortcut_name,
            "message": f"Executed '{shortcut_name}'" if success else f"Failed to execute '{shortcut_name}'",
            "confidence": confidence
        }
        
    except json.JSONDecodeError as e:
        logging.error(f"Shortcut intelligence JSON parse error: {e}")
        return {
            "success": False,
            "shortcut": None,
            "message": "Failed to parse shortcut suggestion",
            "confidence": 0.0
        }
    except Exception as e:
        logging.error(f"Shortcut intelligence error: {e}")
        return {
            "success": False,
            "shortcut": None,
            "message": f"Error: {str(e)}",
            "confidence": 0.0
        }

def get_shortcut_suggestion(command: str) -> str:
    """
    Get shortcut suggestion without executing.
    Useful for confirmation before execution.
    
    Args:
        command: Natural language command
    
    Returns:
        str: Shortcut name or None
    """
    result = intelligently_execute_shortcut(command)
    if result["success"]:
        return result["shortcut"]
    return None

