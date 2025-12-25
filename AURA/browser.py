import pyautogui, time
from session import SESSION

def open_chrome():
    pyautogui.press("win")
    time.sleep(0.5)
    pyautogui.write("chrome")
    pyautogui.press("enter")
    time.sleep(2)
    SESSION["app"] = "chrome"

def open_youtube():
    pyautogui.hotkey("ctrl","l")
    pyautogui.write("https://youtube.com")
    pyautogui.press("enter")
    time.sleep(3)
    SESSION["site"] = "youtube"

def youtube_search(query):
    if SESSION["site"] != "youtube":
        open_youtube()
    pyautogui.press("/")
    pyautogui.write(query)
    pyautogui.press("enter")
    time.sleep(3)

def play_first_video():
    pyautogui.press("esc")
    for _ in range(3):
        pyautogui.press("tab")
    pyautogui.press("enter")
