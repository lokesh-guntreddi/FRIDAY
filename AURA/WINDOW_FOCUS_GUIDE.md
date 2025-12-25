# Window Focus Tracking Guide

This guide shows you how to use window focus tracking for various tasks in FRIDAY.

## Overview

FRIDAY tracks window focus changes automatically through three systems:

- **GlobalContextMemory** - Updates context every 2 seconds
- **BackgroundWatchers** - Monitors context changes
- **SystemEventTracker** - Tracks system-level window events

## Quick Start

```python
from window_focus_utils import (
    ensure_app_focused,
    wait_for_window_focus,
    is_app_active,
    execute_with_focus,
    get_current_window_info
)
```

## Common Use Cases

### 1. Ensure Chrome is Focused Before Browser Actions

**Problem**: Browser actions fail because Chrome isn't focused.

**Solution**: Use `ensure_app_focused()` before browser actions.

```python
from window_focus_utils import ensure_app_focused
from browser_actions import chrome_search

# Before searching, ensure Chrome is focused
if ensure_app_focused("chrome"):
    chrome_search("github")
else:
    print("Failed to focus Chrome")
```

### 2. Wait for App to Open and Focus

**Problem**: App launches but isn't ready yet.

**Solution**: Use `wait_for_window_focus()` to wait for the app.

```python
from window_focus_utils import wait_for_window_focus
from app_launcher import open_app_via_search

# Open Chrome
open_app_via_search("chrome")

# Wait for Chrome to be focused (max 5 seconds)
if wait_for_window_focus("chrome", timeout=5.0):
    # Chrome is now focused and ready
    chrome_search("python tutorial")
else:
    print("Chrome didn't focus in time")
```

### 3. Execute Actions Only When App is Active

**Problem**: Actions should only run when a specific app is active.

**Solution**: Use `execute_with_focus()` to ensure app is focused.

```python
from window_focus_utils import execute_with_focus
from browser_actions import chrome_search

def search_github():
    chrome_search("github")

# Only execute if Chrome is focused (will auto-focus if needed)
execute_with_focus("chrome", search_github)
```

### 4. Check Current Window Before Actions

**Problem**: Need to know what window is active before performing actions.

**Solution**: Use `get_current_window_info()` or `is_app_active()`.

```python
from window_focus_utils import get_current_window_info, is_app_active

# Method 1: Get full window info
window_info = get_current_window_info()
if window_info:
    print(f"Active window: {window_info.get('title')}")
    print(f"Is browser: {window_info.get('is_browser')}")
    print(f"Browser type: {window_info.get('browser_type')}")

# Method 2: Simple check
if is_app_active("chrome"):
    print("Chrome is active!")
```

### 5. Monitor Window Changes

**Problem**: Need to react when user switches windows.

**Solution**: Use `monitor_window_changes()` callback.

```python
from window_focus_utils import monitor_window_changes

def on_window_change(window_title, app_name):
    print(f"User switched to: {window_title} ({app_name})")

    # React to specific windows
    if "chrome" in window_title.lower():
        print("Chrome is now active - ready for browser commands")
    elif "notepad" in window_title.lower():
        print("Notepad is active - ready for text editing")

# Start monitoring (runs in background)
monitor_window_changes(on_window_change, interval=1.0)
```

### 6. Wait for User to Switch Windows

**Problem**: Need to wait for user to manually switch to a different window.

**Solution**: Use `wait_for_window_change()`.

```python
from window_focus_utils import wait_for_window_change

# Wait for user to switch from current window
print("Please switch to Chrome...")
new_window = wait_for_window_change(timeout=10.0)

if new_window:
    print(f"User switched to: {new_window}")
    # Now perform actions in the new window
else:
    print("User didn't switch windows")
```

### 7. Browser-Specific Actions

**Problem**: Need to detect if any browser is active.

**Solution**: Use `is_browser_active()` and `get_active_browser_type()`.

```python
from window_focus_utils import is_browser_active, get_active_browser_type

if is_browser_active():
    browser_type = get_active_browser_type()

    if browser_type == "chrome":
        # Chrome-specific actions
        chrome_search("github")
    elif browser_type == "edge":
        # Edge-specific actions
        print("Edge is active")
```

## Integration Examples

### Example 1: Safe Browser Search

```python
from window_focus_utils import ensure_app_focused
from browser_actions import chrome_search

def safe_chrome_search(query: str) -> bool:
    """Safely search in Chrome, ensuring it's focused first."""
    if ensure_app_focused("chrome", auto_focus=True):
        chrome_search(query)
        return True
    return False

# Usage
safe_chrome_search("python tutorial")
```

### Example 2: Context-Aware Actions

```python
from window_focus_utils import get_current_window_info, is_app_active

def context_aware_action():
    """Perform actions based on current window context."""
    window_info = get_current_window_info()

    if not window_info:
        print("No window info available")
        return

    window_title = window_info.get("title", "").lower()

    if "chrome" in window_title:
        print("Chrome is active - browser actions available")
    elif "notepad" in window_title:
        print("Notepad is active - text editing available")
    elif "code" in window_title or "cursor" in window_title:
        print("Code editor is active - coding actions available")
```

### Example 3: Verify Action Success

```python
from window_focus_utils import wait_for_window_focus, verify_window_focused
from app_launcher import open_app_via_search

def open_and_verify_chrome() -> bool:
    """Open Chrome and verify it's focused."""
    # Open Chrome
    open_app_via_search("chrome")

    # Wait for Chrome to focus (with timeout)
    if wait_for_window_focus("chrome", timeout=5.0):
        # Double-check it's actually focused
        if verify_window_focused("chrome"):
            print("Chrome is open and focused!")
            return True

    print("Failed to open/focus Chrome")
    return False
```

## Advanced: Custom Focus Logic

```python
from window_focus_utils import get_current_window_info, focus_app_window
import time

def smart_focus_with_retry(app_name: str, max_retries: int = 3) -> bool:
    """Focus an app with retry logic."""
    for attempt in range(max_retries):
        if focus_app_window(app_name, timeout=2.0):
            time.sleep(0.5)  # Give window time to fully focus

            window_info = get_current_window_info()
            if window_info and app_name.lower() in window_info.get("title", "").lower():
                return True

        logging.warning(f"[SMART FOCUS] Attempt {attempt + 1} failed, retrying...")
        time.sleep(1.0)

    return False
```

## Best Practices

1. **Always verify focus after focusing**: Use `verify_window_focused()` after `focus_app_window()`
2. **Use timeouts**: Don't wait indefinitely - use reasonable timeouts (3-5 seconds)
3. **Handle failures gracefully**: Always check return values and provide fallbacks
4. **Log focus operations**: Use logging to track focus changes for debugging
5. **Don't poll too frequently**: Use intervals of 0.2-1.0 seconds for checks

## Troubleshooting

### Chrome not focusing after launch

```python
# Solution: Use wait_for_window_focus with longer timeout
if wait_for_window_focus("chrome", timeout=10.0):
    # Chrome is focused
```

### Multiple focus attempts needed

```python
# Solution: Add retry logic
for _ in range(3):
    if ensure_app_focused("chrome"):
        break
    time.sleep(1.0)
```

### Focus verification fails

```python
# Solution: Add delay after focus
focus_app_window("chrome")
time.sleep(0.5)  # Give window time to fully focus
verify_window_focused("chrome")
```

## API Reference

See `window_focus_utils.py` for complete function documentation.
