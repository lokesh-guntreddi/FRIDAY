import re, json
from ai_chat import ask_general

PROMPT = """
You are a STRICT intent classifier.

Classify the command into:
KNOWLEDGE | APP | FILE | MEDIA | COMMUNICATION | MULTI

Return JSON only.

Schema:
{
  "type": "",
  "app": "",
  "query": "",
  "steps": []
}
"""

def get_intent(text):
    raw = ask_general(PROMPT + "\nUser: " + text)
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError("Invalid intent")
    return json.loads(match.group())
