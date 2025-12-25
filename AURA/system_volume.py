"""
System Volume Control Module
Controls Windows system volume (not YouTube-specific)
"""

import pyautogui
import time
import logging
import sys

def increase_volume(steps: int = 5):
    """
    Increase system volume using Windows volume up key.
    
    Args:
        steps: Number of times to press volume up (default: 5)
    
    Returns:
        True if successful
    """
    try:
        logging.info(f"[SYSTEM VOLUME] Increasing volume ({steps} steps)")
        for _ in range(steps):
            pyautogui.press("volumeup")
            time.sleep(0.1)
        return True
    except Exception as e:
        logging.error(f"[SYSTEM VOLUME] Error increasing volume: {e}")
        return False

def decrease_volume(steps: int = 5):
    """
    Decrease system volume using Windows volume down key.
    
    Args:
        steps: Number of times to press volume down (default: 5)
    
    Returns:
        True if successful
    """
    try:
        logging.info(f"[SYSTEM VOLUME] Decreasing volume ({steps} steps)")
        for _ in range(steps):
            pyautogui.press("volumedown")
            time.sleep(0.1)
        return True
    except Exception as e:
        logging.error(f"[SYSTEM VOLUME] Error decreasing volume: {e}")
        return False

def mute_unmute():
    """
    Toggle system mute using Windows mute key.
    
    Returns:
        True if successful
    """
    try:
        logging.info("[SYSTEM VOLUME] Toggling mute")
        pyautogui.press("volumemute")
        time.sleep(0.2)
        return True
    except Exception as e:
        logging.error(f"[SYSTEM VOLUME] Error toggling mute: {e}")
        return False

def set_volume_percent(percent: int):
    """
    Set system volume to a specific percentage.
    Uses keyboard method: reset to 0%, then increase to target.
    
    Args:
        percent: Volume percentage (0-100)
    
    Returns:
        True if successful
    """
    try:
        logging.info(f"[SYSTEM VOLUME] Setting volume to {percent}%")
        
        # Ensure percent is in valid range
        percent = max(0, min(100, percent))
        
        # Method: Reset to 0%, then increase to target
        # Each volume up/down press changes volume by ~2%
        # So: 50 presses down = 100% → 0%, then N presses up = 0% → target%
        
        # Step 1: Reset volume to 0% by pressing volume down many times
        # Each press decreases by ~2%, so 50 presses should get us to 0%
        logging.info("[SYSTEM VOLUME] Resetting volume to 0%...")
        for _ in range(50):
            pyautogui.press("volumedown")
            time.sleep(0.01)  # Small delay between presses
        
        # Wait a moment for volume to settle at 0%
        time.sleep(0.3)
        
        # Step 2: Calculate number of volume up steps needed
        # Each volume up increases by ~2%, so for 30% we need 15 steps (30 / 2 = 15)
        # For 50% we need 25 steps, for 100% we need 50 steps
        volume_steps = round(percent / 2)
        volume_steps = max(0, min(50, volume_steps))  # Limit to 0-50 steps (0-100%)
        
        # Step 3: Increase volume to desired level
        logging.info(f"[SYSTEM VOLUME] Increasing volume to {percent}% ({volume_steps} steps)...")
        for _ in range(volume_steps):
            pyautogui.press("volumeup")
            time.sleep(0.01)  # Small delay between presses
        
        # Wait for volume to settle
        time.sleep(0.3)
        
        logging.info(f"[SYSTEM VOLUME] Volume set to {percent}%")
        return True
        
    except Exception as e:
        logging.error(f"[SYSTEM VOLUME] Error setting volume: {e}")
        return False

def get_volume_level():
    """
    Get current system volume level (0-100).
    Note: This is approximate as Windows doesn't expose volume easily.
    
    Returns:
        Approximate volume level (0-100) or None if unavailable
    """
    try:
        # This is a placeholder - Windows doesn't easily expose current volume
        # Would need Windows API or third-party library
        logging.debug("[SYSTEM VOLUME] Volume level check not fully implemented")
        return None
    except Exception as e:
        logging.debug(f"[SYSTEM VOLUME] Error getting volume level: {e}")
        return None

