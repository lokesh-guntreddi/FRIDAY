import json
import os
import requests
from dotenv import load_dotenv
from vision_utils import capture_and_encode

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-2.5-flash"

PERCEPTION_PROMPT = """
Describe visible UI elements.

Return ONLY JSON with:
- text_fields [{label, x, y}]
- buttons [{label, x, y}]
- focused_element {type, x, y} or null

DO NOT suggest actions.
DO NOT explain.
"""

def perceive_screen() -> dict:
    """Analyze screen and return UI elements"""
    if not GEMINI_API_KEY or GEMINI_API_KEY.strip() == "" or "YOUR_" in GEMINI_API_KEY:
        print("[PERCEPTION] GEMINI_API_KEY not set. Please add it to .env file")
        return {}
    
    try:
        image_b64 = capture_and_encode()
        if not image_b64:
            return {}

        payload = {
            "contents": [{
                "parts": [
                    {"text": PERCEPTION_PROMPT},
                    {"inline_data": {
                        "mime_type": "image/png",
                        "data": image_b64
                    }}
                ]
            }]
        }

        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1/models/{MODEL}:generateContent?key={GEMINI_API_KEY}",
            json=payload,
            timeout=20
        )
        
        if r.status_code != 200:
            print(f"[PERCEPTION ERROR] API returned {r.status_code}: {r.text}")
            return {}

        text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        
        # Extract JSON from response
        start = text.find("{")
        end = text.rfind("}") + 1
        if start == -1 or end == 0:
            return {}
        
        return json.loads(text[start:end])

    except Exception as e:
        print(f"[PERCEPTION ERROR] {e}")
        return {}
