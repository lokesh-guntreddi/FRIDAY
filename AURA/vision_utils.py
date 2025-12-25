import pyautogui
import base64
import io

def capture_and_encode():
    """
    Takes a screenshot and returns base64-encoded PNG image
    """
    screenshot = pyautogui.screenshot()

    buffer = io.BytesIO()
    screenshot.save(buffer, format="PNG")
    image_bytes = buffer.getvalue()

    encoded = base64.b64encode(image_bytes).decode("utf-8")
    return encoded
