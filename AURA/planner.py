import json
from ai_chat import ask_general

PLANNER_PROMPT = """
You are a UI planner.

Given:
- User goal
- UI perception

Decide the NEXT SINGLE action.

Rules:
- ONE action only
- If goal is achieved, return {"action":"DONE"}
- No explanations

Valid actions:
{"action":"CLICK","x":123,"y":456}
{"action":"TYPE","text":"hello"}
{"action":"KEY","key":"enter"}
{"action":"DONE"}
"""

def decide_next_action(goal: dict, perception: dict) -> dict:
    if not perception:
        return {"action": "DONE"}

    prompt = f"""
GOAL:
{json.dumps(goal, indent=2)}

UI:
{json.dumps(perception, indent=2)}
"""

    raw = ask_general(PLANNER_PROMPT + prompt)
    print("[PLANNER RAW]", raw)

    try:
        return json.loads(raw)
    except:
        return {"action": "DONE"}
