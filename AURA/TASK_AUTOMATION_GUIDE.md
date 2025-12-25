# Task Automation Guide - Using System Tracker

This guide shows you how to use the System Tracker to automate tasks based on system events.

## Overview

The Task Automation system reacts to system events and performs tasks automatically:
- **App Open/Close** → React when apps launch or close
- **Window Focus Change** → React when user switches windows
- **File Created** → Process new files automatically
- **Download Complete** → Handle completed downloads

## Quick Start

```python
from task_automation import get_automation

# Get automation instance
automation = get_automation()

# Define condition (when to run)
def when_chrome_opens(event_data):
    return event_data.get("app") == "chrome"

# Define action (what to do)
def maximize_chrome(event_data):
    from window_manager import safe_maximize_if_needed
    safe_maximize_if_needed()

# Register task
automation.register_task("app_open", when_chrome_opens, maximize_chrome, "Maximize Chrome")

# Start automation
automation.start()
```

## Event Types

### 1. `app_open`
Triggered when an app is detected as opened.

**Event Data:**
```python
{
    "app": "chrome",  # App name (lowercase)
    "action": "open"
}
```

**Example:**
```python
def chrome_opened(event_data):
    return event_data.get("app") == "chrome"

def maximize_chrome(event_data):
    from window_manager import safe_maximize_if_needed
    safe_maximize_if_needed()

automation.register_task("app_open", chrome_opened, maximize_chrome, "Maximize Chrome")
```

### 2. `app_close`
Triggered when an app is detected as closed.

**Event Data:**
```python
{
    "app": "chrome",
    "action": "close"
}
```

**Example:**
```python
def chrome_closed(event_data):
    return event_data.get("app") == "chrome"

def cleanup_chrome(event_data):
    from session import SESSION
    if SESSION.get("app") == "chrome":
        SESSION["app"] = None
        SESSION["site"] = None
    logging.info("Chrome closed, cleaned up session")

automation.register_task("app_close", chrome_closed, cleanup_chrome, "Cleanup when Chrome closes")
```

### 3. `window_focus`
Triggered when window focus changes.

**Event Data:**
```python
{
    "window_title": "Google Chrome",
    "app": "chrome",
    "previous": "Notepad"
}
```

**Example:**
```python
def chrome_window_active(event_data):
    window_title = event_data.get("window_title", "").lower()
    return "chrome" in window_title

def ensure_chrome_focused(event_data):
    from window_focus_utils import ensure_app_focused
    ensure_app_focused("chrome", auto_focus=True)

automation.register_task("window_focus", chrome_window_active, ensure_chrome_focused, "Focus Chrome when active")
```

### 4. `file_created`
Triggered when a file is created (requires implementation).

**Event Data:**
```python
{
    "file_path": "C:\\Users\\...\\file.txt",
    "file_type": "txt"
}
```

### 5. `download_complete`
Triggered when a download completes (requires implementation).

**Event Data:**
```python
{
    "file_path": "C:\\Users\\...\\Downloads\\file.zip",
    "file_type": "zip"
}
```

## Common Use Cases

### Use Case 1: Auto-Maximize Apps

```python
def any_app_opened(event_data):
    return True  # Run for all apps

def maximize_app(event_data):
    from window_manager import safe_maximize_if_needed
    safe_maximize_if_needed()

automation.register_task("app_open", any_app_opened, maximize_app, "Maximize all apps when opened")
```

### Use Case 2: Context-Aware Updates

```python
def window_changed(event_data):
    return True  # Always update

def update_context(event_data):
    from session import SESSION
    window_title = event_data.get("window_title", "").lower()
    
    if "chrome" in window_title:
        SESSION["app"] = "chrome"
        if "youtube" in window_title:
            SESSION["site"] = "youtube"
    elif "notepad" in window_title:
        SESSION["app"] = "notepad"

automation.register_task("window_focus", window_changed, update_context, "Update context on window change")
```

### Use Case 3: Auto-Focus Chrome for Browser Actions

```python
def chrome_window(event_data):
    window_title = event_data.get("window_title", "").lower()
    return "chrome" in window_title

def focus_chrome(event_data):
    from window_focus_utils import ensure_app_focused
    ensure_app_focused("chrome", auto_focus=True)

automation.register_task("window_focus", chrome_window, focus_chrome, "Auto-focus Chrome")
```

### Use Case 4: Log All Window Changes

```python
def log_all_changes(event_data):
    window_title = event_data.get("window_title", "Unknown")
    previous = event_data.get("previous", "Unknown")
    logging.info(f"Window: {previous} → {window_title}")

automation.register_task("window_focus", lambda e: True, log_all_changes, "Log window changes")
```

### Use Case 5: React to Specific Apps

```python
def notepad_opened(event_data):
    app = event_data.get("app", "").lower()
    return "notepad" in app

def welcome_message(event_data):
    import pyautogui
    import time
    time.sleep(1.0)  # Wait for Notepad to be ready
    pyautogui.write("Welcome! This was added automatically.")

automation.register_task("app_open", notepad_opened, welcome_message, "Welcome message in Notepad")
```

## Advanced Examples

### Example 1: Conditional Task Execution

```python
def chrome_with_youtube(event_data):
    window_title = event_data.get("window_title", "").lower()
    return "chrome" in window_title and "youtube" in window_title

def prepare_youtube(event_data):
    from session import SESSION
    SESSION["app"] = "chrome"
    SESSION["site"] = "youtube"
    logging.info("YouTube detected, context updated")

automation.register_task("window_focus", chrome_with_youtube, prepare_youtube, "Detect YouTube")
```

### Example 2: Chain Multiple Tasks

```python
def chrome_opened(event_data):
    return event_data.get("app") == "chrome"

def task_chain(event_data):
    # Task 1: Maximize
    from window_manager import safe_maximize_if_needed
    safe_maximize_if_needed()
    
    # Task 2: Focus
    from window_focus_utils import ensure_app_focused
    ensure_app_focused("chrome", auto_focus=True)
    
    # Task 3: Update context
    from session import SESSION
    SESSION["app"] = "chrome"

automation.register_task("app_open", chrome_opened, task_chain, "Chrome setup chain")
```

### Example 3: Execute FRIDAY Commands

```python
def chrome_opened(event_data):
    return event_data.get("app") == "chrome"

def auto_search(event_data):
    from logic import process_command
    # Execute a FRIDAY command
    process_command("search python tutorial")
    # Note: Be careful with auto-commands!

automation.register_task("app_open", chrome_opened, auto_search, "Auto-search on Chrome open")
```

## Managing Tasks

### List All Tasks

```python
automation = get_automation()
tasks = automation.list_tasks()
print(tasks)
# Output:
# {
#     "app_open": ["Maximize Chrome", "Welcome message in Notepad"],
#     "window_focus": ["Update context", "Log window changes"]
# }
```

### Remove a Task

```python
automation.remove_task("app_open", "Maximize Chrome")
```

### Stop Automation

```python
automation.stop()
```

## Integration with Main Application

To integrate task automation into your main application:

```python
# In main.py or agent.py
from task_automation import get_automation
from task_examples import initialize_all_tasks

# Initialize tasks when app starts
def initialize_app():
    initialize_all_tasks()  # Sets up common tasks
    # Or setup custom tasks
    automation = get_automation()
    automation.start()

# In cleanup
def cleanup_app():
    automation = get_automation()
    automation.stop()
```

## Best Practices

1. **Keep tasks lightweight**: Tasks should execute quickly to avoid blocking
2. **Use conditions wisely**: Don't run tasks for every event - use conditions to filter
3. **Handle errors**: Wrap task actions in try-except blocks
4. **Log everything**: Use logging to track what tasks are running
5. **Test carefully**: Auto-tasks can be disruptive - test thoroughly
6. **Don't over-automate**: Only automate tasks that genuinely help

## Troubleshooting

### Tasks not running?
- Check if automation is started: `automation.running`
- Check if tracker is running: `automation.tracker._running`
- Check logs for errors

### Too many tasks running?
- Add more specific conditions
- Use `remove_task()` to remove unwanted tasks
- Check `list_tasks()` to see what's registered

### Performance issues?
- Reduce task complexity
- Increase tracker sleep interval (in `system_event_tracker.py`)
- Limit number of tasks per event type

## API Reference

### `TaskAutomation.register_task(event_type, condition, action, description)`
Register a new task.

### `TaskAutomation.start()`
Start the automation system.

### `TaskAutomation.stop()`
Stop the automation system.

### `TaskAutomation.list_tasks()`
List all registered tasks.

### `TaskAutomation.remove_task(event_type, description)`
Remove a task by description.

### `get_automation()`
Get the global TaskAutomation instance.

## Examples File

See `task_examples.py` for ready-to-use task examples that you can copy and customize.

