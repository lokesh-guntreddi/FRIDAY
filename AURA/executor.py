import pyautogui
import time

def execute_key(key):
    pyautogui.press(key)
    time.sleep(0.3)

def execute_text(text):
    pyautogui.write(text, interval=0.05)
    time.sleep(0.3)
