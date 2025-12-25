import json
import re
import logging
from ai_chat import ask_general

INTENT_PROMPT = """
You are an intent extraction engine. Classify user commands and extract structured intent.

IMPORTANT: 
- If command is just "enter" (alone), it should be type "shortcut" with action "enter" (to press Enter key)
- If command starts with "write" or "type", it should be type "write" (NOT "knowledge")
- If command starts with "enter " (with space and text), it should be type "write" (to type text)

Return ONLY valid JSON. No explanations. No markdown.

Schema:
{
  "type": "knowledge|app_launch|browser|file|shortcut|write|whatsapp|gmail|vision|youtube|click|system_volume",
  "app": "<application name if applicable>",
  "action": "<shortcut action if type is shortcut>",
  "target": "<element description if type is click>",
  "steps": [
    {"action":"search","query":"text"},
    {"action":"play","nth":1},
    {"action":"pause"},
    {"action":"resume"},
    {"action":"next"},
    {"action":"previous"},
    {"action":"replay"},
    {"action":"fast_forward","seconds":10},
    {"action":"rewind","seconds":10},
    {"action":"volume_up"},
    {"action":"volume_down"},
    {"action":"set_volume","percent":50},
    {"action":"mute"},
    {"action":"fullscreen"},
    {"action":"exit_fullscreen"},
    {"action":"theater_mode"},
    {"action":"picture_in_picture"},
    {"action":"mini_player"},
    {"action":"increase_speed"},
    {"action":"decrease_speed"},
    {"action":"set_speed","speed":1.5},
    {"action":"reset_speed"},
    {"action":"open_comments"},
    {"action":"scroll_comments"},
    {"action":"scroll_to_top"},
    {"action":"like"},
    {"action":"dislike"},
    {"action":"create_folder","name":"folder_name"},
    {"action":"create_file","path":"file.txt"},
    {"action":"write","path":"file.txt","content":"text"},
    {"action":"delete","path":"file.txt"},
    {"action":"open_folder","name":"folder_name"},
    {"action":"open_file","path":"file.txt"}
  ]
}

Intent Types:
- "knowledge": Questions asking for information, explanations, definitions (what is, who is, explain, define)
- "write": Commands to TYPE/WRITE text into input fields
  * "type X" = Direct typing ONLY (types exactly what user says, NO LLM, e.g., "type hello world" → types "hello world")
  * "write X" = ALWAYS uses LLM first, then types LLM response (e.g., "write hello" → LLM generates response → types it)
- "app_launch": Opening applications (notepad, chrome, calculator, etc.)
- "browser": Web searches, YouTube, browsing actions
- "youtube": YouTube-specific controls (playback, audio, navigation, etc.) - ONLY when YouTube is explicitly mentioned or context indicates YouTube
- "system_volume": System-wide volume controls (increase volume, decrease volume, mute, set volume) - when YouTube is NOT mentioned
- "file": File/folder operations (create, delete, open files/folders)
- "shortcut": Keyboard shortcuts (minimize_all, copy, paste, etc.)
- "whatsapp": Open WhatsApp web
- "gmail": Open Gmail
- "vision": Screen analysis, "what's on screen", "analyze screen"
- "click": Click something on screen (e.g., "click submit button", "click login", "click the save button")

KEY DISTINCTION:
- "write a poem" = type "write" (user wants to TYPE a poem into an input field)
- "what is a poem" = type "knowledge" (user is asking a QUESTION)

Examples:

User: what is python
Output: {"type": "knowledge"}

User: open notepad
Output: {"type": "app_launch", "app": "notepad"}

User: open chrome and search youtube
Output: {"type": "browser", "app": "chrome", "steps": [{"action":"search","query":"youtube.com"}]}

User: open chrome and search job application form
Output: {"type": "browser", "app": "chrome", "steps": [{"action":"search","query":"job application form"}]}

User: open chrome and search python tutorial
Output: {"type": "browser", "app": "chrome", "steps": [{"action":"search","query":"python tutorial"}]}

User: search sahana song on youtube
Output: {"type": "browser", "app": "chrome", "steps": [{"action":"search","query":"youtube.com"}, {"action":"search","query":"sahana song"}]}

User: create a folder called projects
Output: {"type": "file", "steps": [{"action":"create_folder","name":"projects"}]}

User: open folder projects
Output: {"type": "file", "steps": [{"action":"open_folder","name":"projects"}]}

User: open the folder called documents
Output: {"type": "file", "steps": [{"action":"open_folder","name":"documents"}]}

User: open file notes.txt
Output: {"type": "file", "steps": [{"action":"open_file","path":"notes.txt"}]}

User: minimize all windows
Output: {"type": "shortcut", "action": "minimize_all"}

User: copy this text
Output: {"type": "shortcut", "action": "copy"}

User: paste it
Output: {"type": "shortcut", "action": "paste"}

User: undo that
Output: {"type": "shortcut", "action": "undo"}

User: open a new tab
Output: {"type": "shortcut", "action": "new_tab"}

User: close this tab
Output: {"type": "shortcut", "action": "close_tab"}

User: maximize the window
Output: {"type": "shortcut", "action": "maximize"}

User: save the file
Output: {"type": "shortcut", "action": "save"}

User: write hello world
Output: {"type": "write", "text": "hello world"}

User: write a poem
Output: {"type": "write", "generate": true}

User: type this is a test
Output: {"type": "write", "text": "this is a test"}

User: write a short story
Output: {"type": "write", "generate": true}

User: type lokesh is good boy
Output: {"type": "write", "text": "lokesh is good boy"}

User: write a quote
Output: {"type": "write", "generate": true}

User: enter
Output: {"type": "shortcut", "action": "enter"}

User: press enter
Output: {"type": "shortcut", "action": "enter"}

User: play the video
Output: {"type": "youtube", "action": "play"}

User: play
Output: {"type": "youtube", "action": "play"}

User: play first video
Output: {"type": "youtube", "action": "play", "nth": 1}

User: play second video
Output: {"type": "youtube", "action": "play", "nth": 2}

User: play 3rd video
Output: {"type": "youtube", "action": "play", "nth": 3}

User: play video number 5
Output: {"type": "youtube", "action": "play", "nth": 5}

User: rewind 10 seconds
Output: {"type": "youtube", "action": "rewind", "seconds": 10}

User: fast forward 30 seconds
Output: {"type": "youtube", "action": "fast_forward", "seconds": 30}

User: set volume to 30 percent
Output: {"type": "system_volume", "action": "set_volume", "percent": 30}

User: increase volume
Output: {"type": "system_volume", "action": "volume_up"}

User: decrease volume
Output: {"type": "system_volume", "action": "volume_down"}

User: mute
Output: {"type": "system_volume", "action": "mute"}

User: unmute
Output: {"type": "system_volume", "action": "mute"}

User: set youtube volume to 50
Output: {"type": "youtube", "action": "set_volume", "percent": 50}

User: increase youtube volume
Output: {"type": "youtube", "action": "volume_up"}

User: go fullscreen
Output: {"type": "youtube", "action": "fullscreen"}

User: play at 1.25x speed
Output: {"type": "youtube", "action": "set_speed", "speed": 1.25}

User: open comments
Output: {"type": "youtube", "action": "open_comments"}

User: like this video
Output: {"type": "youtube", "action": "like"}

User: next video
Output: {"type": "youtube", "action": "next"}

User: click submit button
Output: {"type": "click", "target": "submit button"}

User: click login
Output: {"type": "click", "target": "login"}

User: click the save button
Output: {"type": "click", "target": "save button"}

User: click here
Output: {"type": "click", "target": "here"}
"""

def extract_intent(command: str) -> dict:
    """Extract intent from user command with error handling"""
    try:
        full_prompt = INTENT_PROMPT + "\n\nUser: " + command + "\nOutput:"
        raw = ask_general(full_prompt)
        
        if not raw or raw.strip() == "":
            logging.warning("Empty intent response, defaulting to knowledge")
            return {"type": "knowledge"}
        
        # Clean the response - remove markdown code blocks if present
        raw = raw.strip()
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        
        # Extract JSON object
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start == -1 or end == 0:
            logging.warning("No JSON found in intent response, defaulting to knowledge")
            return {"type": "knowledge"}
        
        intent = json.loads(raw[start:end])
        
        # Validate intent structure
        if not isinstance(intent, dict):
            return {"type": "knowledge"}
        
        # Ensure type is set
        if "type" not in intent:
            # Fallback: check if command is a write command
            command_lower = command.lower().strip()
            if command_lower.startswith(("write", "type", "enter")):
                logging.info(f"[INTENT] Fallback: Detected write command: {command}")
                intent["type"] = "write"
            else:
                intent["type"] = "knowledge"
        
        # Additional validation: if command starts with write/type but was classified as knowledge, fix it
        command_lower = command.lower().strip()
        if intent.get("type") == "knowledge" and command_lower.startswith(("write", "type", "enter")):
            logging.warning(f"[INTENT] Misclassification detected, correcting 'knowledge' to 'write' for: {command}")
            intent["type"] = "write"
        
        logging.info(f"[INTENT] Extracted: {intent}")
        return intent
        
    except json.JSONDecodeError as e:
        logging.error(f"JSON decode error in intent extraction: {e}")
        logging.error(f"Raw response: {raw}")
        return {"type": "knowledge"}
    except Exception as e:
        logging.error(f"Intent extraction error: {e}")
        return {"type": "knowledge"}
