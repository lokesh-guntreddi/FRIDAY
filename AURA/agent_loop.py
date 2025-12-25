from session import SESSION
import pyautogui
import time
from intent_extractor import extract_intent
from app_launcher import minimize_all, open_app_via_search, maximize_window

def run_agent(command: str):
    intent = extract_intent(command)

    # 🔹 OPEN APP ONLY IF NEEDED
    if SESSION["app"] != intent["app"]:
        minimize_all()
        open_app_via_search(intent["app"])
        maximize_window()
        SESSION["app"] = intent["app"]
        SESSION["site"] = None

    # 🔹 EXECUTE STEPS
    for step in intent.get("steps", []):
        if step["action"] == "search":
            query = step["query"]

            # 🔥 IF ON YOUTUBE → SEARCH INSIDE YOUTUBE
            if SESSION["site"] == "youtube":
                search_youtube(query)

            # 🔥 FIRST SEARCH = WEBSITE SEARCH
            else:
                chrome_search(query)

                if "youtube" in query.lower():
                    SESSION["site"] = "youtube"
def chrome_search(query):
    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.3)
    pyautogui.write(query, interval=0.05)
    pyautogui.press("enter")
    time.sleep(3)

def search_youtube(query):
    # YouTube search shortcut: /
    pyautogui.press("/")
    time.sleep(0.3)
    pyautogui.write(query, interval=0.05)
    pyautogui.press("enter")
    time.sleep(3)
