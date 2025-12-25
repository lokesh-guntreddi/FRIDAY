"""
Advanced YouTube Controls Module
Comprehensive YouTube playback, audio, and navigation controls
"""

import pyautogui
import time
import logging
import re
try:
    from dom_actions import yt_play_first_video_dom, yt_open_comments_dom, yt_like_video_dom
except Exception:
    yt_play_first_video_dom = None
    yt_open_comments_dom = None
    yt_like_video_dom = None

# ============= PLAYBACK CONTROL =============

def play_video(nth: int = 1, from_search: bool = True):
    """
    Play the nth video in search results (1 = first, 2 = second, etc.)
    If from_search=False, just resumes current video (presses space/k)
    
    Efficient method (no fixed tab count):
    - Close any dialogs with ESC
    - Use Tab a few times until video title is highlighted (varies based on page)
    - Use arrow keys to navigate to nth video
    - Press Enter to play
    """
    try:
        if not from_search:
            # Just resume/play current video using 'k' (YouTube's play/pause toggle)
            pyautogui.press("k")
            time.sleep(0.3)
            logging.info("[YOUTUBE] Resumed/played current video")
            return True
        
        # DOM-first attempt for first video when on YouTube
        if from_search and nth == 1 and yt_play_first_video_dom:
            try:
                if yt_play_first_video_dom():
                    return True
            except Exception:
                pass

        # Playing from search results (keyboard fallback)
        # Step 1: Close any open menus/overlays
        pyautogui.press("esc")
        time.sleep(0.2)
        pyautogui.press("esc")  # Ensure menu is closed
        time.sleep(0.2)
        
        # Step 2: Click on page to ensure focus
        pyautogui.click(200, 200)
        time.sleep(0.2)
        
        # Step 3: Use Tab to navigate to video list (number varies)
        # Tab a reasonable number of times to get close to video list
        # Then use arrow keys for precise navigation
        logging.info("[YOUTUBE] Navigating to video list (adaptive method)...")
        for _ in range(10):  # Start with 10 tabs to get into video area
            pyautogui.press("tab")
            time.sleep(0.1)
        
        time.sleep(0.3)
        
        # Step 4: Use arrow keys to navigate to nth video
        # Arrow keys work reliably on search results
        if nth == 1:
            # First video - press Enter (should be near it after tabs)
            pyautogui.press("enter")
        else:
            # Navigate to nth video using arrow keys
            # Go up first to ensure we're at the start, then down to nth
            pyautogui.press("up")  # Go to beginning
            time.sleep(0.1)
            for _ in range(nth):
                pyautogui.press("down")
                time.sleep(0.15)
            pyautogui.press("enter")
        
        time.sleep(2.5)  # Wait for video to start loading
        logging.info(f"[YOUTUBE] Playing {nth} video from search results (adaptive tab + arrow keys)")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] play_video({nth}, from_search={from_search}): {e}")
        import traceback
        logging.error(traceback.format_exc())
        return False

def pause_video():
    """Pause video playback - Use 'k' key (YouTube's play/pause toggle)"""
    try:
        pyautogui.press("k")
        time.sleep(0.2)
        logging.info("[YOUTUBE] Paused video")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] pause_video: {e}")
        return False

def resume_video():
    """Resume video playback - Use 'k' key (YouTube's play/pause toggle)"""
    try:
        pyautogui.press("k")
        time.sleep(0.2)
        logging.info("[YOUTUBE] Resumed video")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] resume_video: {e}")
        return False

def next_video():
    """Go to next video - Use Shift+N keyboard shortcut"""
    try:
        pyautogui.hotkey("shift", "n")
        time.sleep(0.5)
        logging.info("[YOUTUBE] Next video")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] next_video: {e}")
        return False

def previous_video():
    """Go to previous video - Use Shift+P keyboard shortcut"""
    try:
        pyautogui.hotkey("shift", "p")
        time.sleep(0.5)
        logging.info("[YOUTUBE] Previous video")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] previous_video: {e}")
        return False

def replay_video():
    """Replay current video - Go to beginning and play"""
    try:
        pyautogui.press("0")  # Seek to beginning (0%)
        time.sleep(0.2)
        pyautogui.press("k")  # Play (k toggles play/pause)
        time.sleep(0.2)
        logging.info("[YOUTUBE] Replayed video")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] replay_video: {e}")
        return False

def fast_forward(seconds: int = 10):
    """
    Fast forward by specified seconds (default 10)
    YouTube: 'l' key = +10 seconds per press
    """
    try:
        # Use 'l' key - each press fast forwards 10 seconds
        presses = max(1, seconds // 10)
        for _ in range(presses):
            pyautogui.press("l")
            time.sleep(0.1)
        logging.info(f"[YOUTUBE] Fast forwarded {seconds} seconds")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] fast_forward({seconds}): {e}")
        return False

def rewind(seconds: int = 10):
    """
    Rewind by specified seconds (default 10)
    YouTube: 'j' key = -10 seconds per press
    """
    try:
        # Use 'j' key - each press rewinds 10 seconds
        presses = max(1, seconds // 10)
        for _ in range(presses):
            pyautogui.press("j")
            time.sleep(0.1)
        logging.info(f"[YOUTUBE] Rewound {seconds} seconds")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] rewind({seconds}): {e}")
        return False

# ============= AUDIO CONTROL =============

def increase_volume():
    """Increase YouTube volume"""
    try:
        pyautogui.press("volumeup")
        time.sleep(0.2)
        logging.info("[YOUTUBE] Volume increased")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] increase_volume: {e}")
        return False

def decrease_volume():
    """Decrease YouTube volume"""
    try:
        pyautogui.press("volumedown")
        time.sleep(0.2)
        logging.info("[YOUTUBE] Volume decreased")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] decrease_volume: {e}")
        return False

def mute_video():
    """Mute/unmute video - Use 'm' key (YouTube's mute toggle)"""
    try:
        pyautogui.press("m")
        time.sleep(0.2)
        logging.info("[YOUTUBE] Mute toggled")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] mute_video: {e}")
        return False

def set_volume_percent(percent: int):
    """
    Set volume to specific percentage (0-100)
    YouTube/Windows volume controls: Each press changes by ~2-5%
    We'll use a more accurate approximation
    """
    try:
        # Clamp percent to valid range
        percent = max(0, min(100, percent))
        
        # First, go to minimum (0%) by pressing mute and then volume down many times
        # This ensures we start from a known state
        pyautogui.press("volumemute")  # Mute
        time.sleep(0.1)
        pyautogui.press("volumemute")  # Unmute (back to current level)
        time.sleep(0.1)
        
        # Go to minimum volume first (press volume down ~20 times to ensure minimum)
        for _ in range(20):
            pyautogui.press("volumedown")
            time.sleep(0.02)
        
        # Now press volume up to reach desired percentage
        # Windows volume: typically 50 steps from 0-100%, so each step is ~2%
        # But to be safe, we'll use a more conservative estimate
        # Each volume up press is approximately 2-3% depending on system
        steps_needed = percent // 2  # More conservative: 2% per press
        
        # Limit to reasonable number of presses (max 50)
        steps_needed = min(steps_needed, 50)
        
        for _ in range(steps_needed):
            pyautogui.press("volumeup")
            time.sleep(0.03)
        
        logging.info(f"[YOUTUBE] Volume set to approximately {percent}% ({steps_needed} steps)")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] set_volume_percent({percent}): {e}")
        import traceback
        logging.error(traceback.format_exc())
        return False

def max_volume():
    """Set volume to maximum"""
    try:
        # Press volume up many times to reach max (50 steps should be enough)
        for _ in range(50):
            pyautogui.press("volumeup")
            time.sleep(0.02)
        logging.info("[YOUTUBE] Volume set to maximum")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] max_volume: {e}")
        return False

def silent_mode():
    """Mute video (silent mode) - Use 'm' key"""
    try:
        pyautogui.press("m")  # YouTube's mute toggle
        time.sleep(0.2)
        logging.info("[YOUTUBE] Silent mode activated")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] silent_mode: {e}")
        return False

# ============= SCREEN & PLAYER MODES =============

def fullscreen():
    """Enter fullscreen mode"""
    try:
        pyautogui.press("f")
        time.sleep(0.3)
        logging.info("[YOUTUBE] Entered fullscreen")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] fullscreen: {e}")
        return False

def exit_fullscreen():
    """Exit fullscreen mode"""
    try:
        pyautogui.press("f")
        time.sleep(0.3)
        logging.info("[YOUTUBE] Exited fullscreen")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] exit_fullscreen: {e}")
        return False

def theater_mode():
    """Toggle theater mode"""
    try:
        pyautogui.press("t")
        time.sleep(0.3)
        logging.info("[YOUTUBE] Theater mode toggled")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] theater_mode: {e}")
        return False

def picture_in_picture():
    """Toggle picture-in-picture mode - Note: No direct keyboard shortcut, using ESC to close if open"""
    try:
        # YouTube doesn't have a direct keyboard shortcut to open PiP
        # But ESC closes it if it's open
        # This is a limitation - PiP might need UI automation
        pyautogui.press("esc")
        time.sleep(0.3)
        logging.info("[YOUTUBE] Closed miniplayer/dialogue (PiP requires UI automation to open)")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] picture_in_picture: {e}")
        return False

def mini_player():
    """Toggle mini player mode"""
    try:
        pyautogui.press("i")
        time.sleep(0.3)
        logging.info("[YOUTUBE] Mini player toggled")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] mini_player: {e}")
        return False

# ============= PLAYBACK SETTINGS =============

def increase_speed():
    """Increase playback speed - Use Shift+. (>) keyboard shortcut"""
    try:
        pyautogui.hotkey("shift", ".")
        time.sleep(0.2)
        logging.info("[YOUTUBE] Speed increased")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] increase_speed: {e}")
        return False

def decrease_speed():
    """Decrease playback speed - Use Shift+, (<) keyboard shortcut"""
    try:
        pyautogui.hotkey("shift", ",")
        time.sleep(0.2)
        logging.info("[YOUTUBE] Speed decreased")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] decrease_speed: {e}")
        return False

def set_speed(speed: float):
    """
    Set playback speed (e.g., 1.25, 1.5, 2.0)
    YouTube speeds: 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2
    """
    try:
        speed_map = {
            0.25: "1", 0.5: "2", 0.75: "3",
            1.0: "4", 1.25: "5", 1.5: "6",
            1.75: "7", 2.0: "8"
        }
        
        # Find closest speed
        closest_speed = min(speed_map.keys(), key=lambda x: abs(x - speed))
        key = speed_map[closest_speed]
        
        # Press shift + number key
        pyautogui.hotkey("shift", key)
        time.sleep(0.3)
        logging.info(f"[YOUTUBE] Speed set to {closest_speed}x")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] set_speed({speed}): {e}")
        return False

def reset_speed():
    """Reset playback speed to normal (1x)"""
    try:
        pyautogui.hotkey("shift", "4")  # 1.0x speed
        time.sleep(0.3)
        logging.info("[YOUTUBE] Speed reset to 1x")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] reset_speed: {e}")
        return False

def seek_to_percent(percent: int):
    """
    Seek to specific point in video (0-9 advances to 0%-90% of duration)
    Examples: 0 = beginning, 7 = 70% through video
    """
    try:
        # Clamp percent to 0-9
        key = str(max(0, min(9, percent // 10)))
        pyautogui.press(key)
        time.sleep(0.2)
        logging.info(f"[YOUTUBE] Sought to {percent}% of video")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] seek_to_percent({percent}): {e}")
        return False

# ============= YOUTUBE NAVIGATION =============

def search_youtube(query: str):
    """Search within YouTube"""
    try:
        pyautogui.press("/")  # Focus search box
        time.sleep(0.3)
        pyautogui.hotkey("ctrl", "a")  # Select all
        pyautogui.write(query, interval=0.05)
        pyautogui.press("enter")
        time.sleep(2)
        logging.info(f"[YOUTUBE] Searched: {query}")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] search_youtube({query}): {e}")
        return False

def open_comments():
    """
    Scroll to comments section on YouTube.
    YouTube doesn't have a direct keyboard shortcut, so we scroll down to comments.
    """
    try:
        # DOM-first
        if yt_open_comments_dom and yt_open_comments_dom():
            return True
    except Exception:
        pass
    try:
        # Fallback: scroll
        logging.info("[YOUTUBE] Scrolling to comments section (fallback)...")
        pyautogui.press("end")
        time.sleep(0.5)
        for _ in range(3):
            pyautogui.press("pageup")
            time.sleep(0.2)
        logging.info("[YOUTUBE] Scrolled to comments section")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] open_comments: {e}")
        return False

def scroll_comments():
    """Scroll down in comments"""
    try:
        pyautogui.press("pagedown")
        time.sleep(0.3)
        logging.info("[YOUTUBE] Scrolled comments")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] scroll_comments: {e}")
        return False

def scroll_to_top():
    """Scroll to top of page"""
    try:
        pyautogui.press("home")
        time.sleep(0.3)
        logging.info("[YOUTUBE] Scrolled to top")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] scroll_to_top: {e}")
        return False

def like_video():
    """
    Like the current video.
    YouTube doesn't have a keyboard shortcut, so we use vision/UI automation to click the like button.
    """
    try:
        # DOM-first
        if yt_like_video_dom and yt_like_video_dom():
            return True
    except Exception:
        pass
    try:
        # Vision fallback
        logging.info("[YOUTUBE] Attempting to like video using vision...")
        try:
            from vision import click_element
            success = click_element("like button")
            if success:
                logging.info("[YOUTUBE] Liked video using vision")
                return True
            alternatives = ["thumbs up", "like", "👍"]
            for alt in alternatives:
                if click_element(alt):
                    logging.info(f"[YOUTUBE] Liked video using vision (pattern: {alt})")
                    return True
            logging.warning("[YOUTUBE] Could not find like button using vision")
            return False
        except ImportError:
            logging.warning("[YOUTUBE] Vision module not available for like button")
            return False
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] like_video: {e}")
        return False

def dislike_video():
    """Dislike the current video - Use Shift+L keyboard shortcut"""
    try:
        pyautogui.hotkey("shift", "l")  # Dislike shortcut
        time.sleep(0.3)
        logging.info("[YOUTUBE] Disliked video")
        return True
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] dislike_video: {e}")
        return False

def subscribe_channel():
    """Subscribe to current channel (requires UI automation - placeholder)"""
    try:
        # This requires clicking the subscribe button
        # For now, we'll use a keyboard shortcut if available
        # Note: YouTube doesn't have a direct keyboard shortcut for subscribe
        # This would need vision/perception to locate and click the button
        logging.warning("[YOUTUBE] Subscribe requires UI automation - not implemented yet")
        return False
    except Exception as e:
        logging.error(f"[YOUTUBE ERROR] subscribe_channel: {e}")
        return False

