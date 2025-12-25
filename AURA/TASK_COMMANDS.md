# Task Automation Commands - Ready to Use

This guide shows you **exactly what tasks you can do** and **how to use them**.

## 🚀 Quick Start - Test Your Automation

### Test 1: Open Chrome (Auto-Maximize)
```
Command: "open chrome"
Expected: Chrome opens and automatically maximizes
Log: [AUTO TASK] Maximizing Chrome...
```

### Test 2: Switch Windows (Auto-Focus)
```
1. Open Chrome
2. Switch to another window (e.g., Notepad)
3. Switch back to Chrome
Expected: Chrome automatically gets focused
Log: [AUTO TASK] Ensuring Chrome is focused...
```

### Test 3: Window Context Update
```
1. Open Chrome
2. Navigate to YouTube
3. Check logs
Expected: Context automatically updates
Log: [AUTO TASK] Updated context: app=chrome, site=youtube
```

## 📋 Available Tasks (Pre-Configured)

### ✅ Task 1: Auto-Maximize Chrome
**What it does:** Automatically maximizes Chrome when it opens

**How to test:**
```
Voice/Text: "open chrome"
```
**What happens:**
- Chrome opens
- Automatically maximizes
- Log shows: `[AUTO TASK] Maximizing Chrome...`

---

### ✅ Task 2: Auto-Focus Chrome
**What it does:** Ensures Chrome is focused when Chrome window becomes active

**How to test:**
```
1. Open Chrome
2. Switch to another app (Alt+Tab)
3. Switch back to Chrome
```
**What happens:**
- Chrome automatically gets focus
- Ready for browser commands
- Log shows: `[AUTO TASK] Ensuring Chrome is focused...`

---

### ✅ Task 3: Context Auto-Update
**What it does:** Updates FRIDAY's context when you switch windows

**How to test:**
```
1. Open Chrome → Context: app=chrome, site=None
2. Navigate to YouTube → Context: app=chrome, site=youtube
3. Switch to Notepad → Context: app=notepad
```
**What happens:**
- Context updates automatically
- FRIDAY knows what app you're using
- Log shows: `[AUTO TASK] Updated context: app=chrome, site=youtube`

---

### ✅ Task 4: Window Change Logging
**What it does:** Logs all window focus changes for debugging

**How to test:**
```
Switch between different windows
```
**What happens:**
- All window changes are logged
- Log shows: `[AUTO TASK] Window changed: Notepad → Chrome`

---

## 🎯 Custom Tasks You Can Add

### Task A: Auto-Search When Chrome Opens
**Add this to `task_examples.py`:**

```python
def chrome_opened(event_data):
    return event_data.get("app") == "chrome"

def auto_search(event_data):
    from logic import process_command
    process_command("search python tutorial")

automation.register_task("app_open", chrome_opened, auto_search, "Auto-search on Chrome open")
```

**Test:**
```
Command: "open chrome"
Expected: Chrome opens AND automatically searches "python tutorial"
```

---

### Task B: Welcome Message in Notepad
**Add this to `task_examples.py`:**

```python
def notepad_opened(event_data):
    app = event_data.get("app", "").lower()
    return "notepad" in app

def welcome_message(event_data):
    import pyautogui
    import time
    time.sleep(1.0)
    pyautogui.write("Welcome! This was added automatically by FRIDAY.")

automation.register_task("app_open", notepad_opened, welcome_message, "Welcome message in Notepad")
```

**Test:**
```
Command: "open notepad"
Expected: Notepad opens with welcome message typed automatically
```

---

### Task C: Auto-Maximize All Apps
**Add this to `task_examples.py`:**

```python
def any_app_opened(event_data):
    return True  # Run for all apps

def maximize_all(event_data):
    from window_manager import safe_maximize_if_needed
    safe_maximize_if_needed()

automation.register_task("app_open", any_app_opened, maximize_all, "Maximize all apps")
```

**Test:**
```
Command: "open notepad" or "open chrome" or any app
Expected: All apps automatically maximize when opened
```

---

### Task D: YouTube Detection
**Add this to `task_examples.py`:**

```python
def youtube_detected(event_data):
    window_title = event_data.get("window_title", "").lower()
    return "youtube" in window_title and "chrome" in window_title

def prepare_youtube(event_data):
    from session import SESSION
    SESSION["app"] = "chrome"
    SESSION["site"] = "youtube"
    logging.info("[AUTO TASK] YouTube detected, context updated")

automation.register_task("window_focus", youtube_detected, prepare_youtube, "Detect YouTube")
```

**Test:**
```
1. Open Chrome
2. Navigate to YouTube
Expected: Context automatically updates to YouTube mode
```

---

### Task E: Cleanup When Chrome Closes
**Add this to `task_examples.py`:**

```python
def chrome_closed(event_data):
    return event_data.get("app") == "chrome"

def cleanup(event_data):
    from session import SESSION
    if SESSION.get("app") == "chrome":
        SESSION["app"] = None
        SESSION["site"] = None
    logging.info("[AUTO TASK] Chrome closed, cleaned up session")

automation.register_task("app_close", chrome_closed, cleanup, "Cleanup when Chrome closes")
```

**Test:**
```
1. Open Chrome
2. Close Chrome
Expected: Session automatically cleaned up
```

---

## 🔧 How to Add Custom Tasks

### Step 1: Edit `task_examples.py`

Open `task_examples.py` and add your task in `setup_common_tasks()`:

```python
def setup_common_tasks():
    automation = get_automation()
    
    # ... existing tasks ...
    
    # YOUR NEW TASK HERE
    def my_condition(event_data):
        # Return True when you want the task to run
        return event_data.get("app") == "chrome"
    
    def my_action(event_data):
        # What to do when condition is True
        from browser_actions import chrome_search
        chrome_search("github")
    
    automation.register_task(
        "app_open",  # Event type
        my_condition,  # Condition function
        my_action,  # Action function
        "My custom task description"  # Description
    )
```

### Step 2: Restart FRIDAY

The task will be active after restart.

---

## 📊 View Active Tasks

### Check What Tasks Are Running

**Python Code:**
```python
from task_automation import get_automation

automation = get_automation()
tasks = automation.list_tasks()
print(tasks)
```

**Output:**
```python
{
    "app_open": ["Maximize Chrome when it opens"],
    "window_focus": [
        "Focus Chrome when Chrome window is active",
        "Update context when window changes",
        "Log window focus changes"
    ]
}
```

---

## 🧪 Testing Commands

### Test All Pre-Configured Tasks

```bash
# Test 1: Auto-maximize
"open chrome"
# Expected: Chrome maximizes automatically

# Test 2: Auto-focus
"open chrome"
# Then manually switch windows and switch back
# Expected: Chrome auto-focuses

# Test 3: Context update
"open chrome"
"search youtube"
# Expected: Context updates to YouTube mode

# Test 4: Window logging
# Switch between windows manually
# Expected: All changes logged
```

---

## 🎨 Advanced Task Examples

### Example 1: Chain Multiple Actions

```python
def chrome_opened(event_data):
    return event_data.get("app") == "chrome"

def setup_chrome(event_data):
    # Action 1: Maximize
    from window_manager import safe_maximize_if_needed
    safe_maximize_if_needed()
    
    # Action 2: Focus
    from window_focus_utils import ensure_app_focused
    ensure_app_focused("chrome", auto_focus=True)
    
    # Action 3: Update context
    from session import SESSION
    SESSION["app"] = "chrome"
    
    logging.info("[AUTO TASK] Chrome fully set up")

automation.register_task("app_open", chrome_opened, setup_chrome, "Full Chrome setup")
```

---

### Example 2: Conditional Task (Only Run Sometimes)

```python
def chrome_with_specific_title(event_data):
    window_title = event_data.get("window_title", "").lower()
    # Only run if Chrome has "GitHub" in title
    return "chrome" in window_title and "github" in window_title

def github_specific_action(event_data):
    logging.info("[AUTO TASK] GitHub page detected in Chrome")

automation.register_task("window_focus", chrome_with_specific_title, github_specific_action, "GitHub detection")
```

---

### Example 3: Execute FRIDAY Commands

```python
def chrome_opened(event_data):
    return event_data.get("app") == "chrome"

def auto_command(event_data):
    from logic import process_command
    # Execute any FRIDAY command
    process_command("search python tutorial")
    # WARNING: Be careful with auto-commands!

automation.register_task("app_open", chrome_opened, auto_command, "Auto-command on Chrome open")
```

---

## 📝 Task Management Commands

### List All Tasks
```python
from task_automation import get_automation
automation = get_automation()
print(automation.list_tasks())
```

### Remove a Task
```python
automation.remove_task("app_open", "Maximize Chrome when it opens")
```

### Stop Automation
```python
automation.stop()
```

### Start Automation
```python
automation.start()
```

---

## 🐛 Debugging Tasks

### Check if Tasks Are Running

**Look for these log messages:**
- `[TASK AUTOMATION] Task automation system started` - System is running
- `[AUTO TASK] Executing task: ...` - Task is executing
- `[AUTO TASK] Maximizing Chrome...` - Specific task running

### Common Issues

**Problem:** Tasks not running
**Solution:**
```python
from task_automation import get_automation
automation = get_automation()
print(f"Running: {automation.running}")  # Should be True
print(f"Tasks: {automation.list_tasks()}")  # Should show tasks
```

**Problem:** Too many tasks running
**Solution:** Make conditions more specific:
```python
# Instead of:
def any_window(event_data):
    return True  # Runs for EVERY window change

# Use:
def specific_window(event_data):
    return "chrome" in event_data.get("window_title", "").lower()  # Only Chrome
```

---

## 🎯 Practical Use Cases

### Use Case 1: Always Maximize Apps
```python
# Add to task_examples.py
def any_app(event_data):
    return True

def maximize(event_data):
    safe_maximize_if_needed()

automation.register_task("app_open", any_app, maximize, "Always maximize")
```

### Use Case 2: Auto-Prepare Chrome for Search
```python
def chrome_active(event_data):
    return "chrome" in event_data.get("window_title", "").lower()

def prepare_search(event_data):
    ensure_app_focused("chrome", auto_focus=True)
    # Chrome is now ready for search commands

automation.register_task("window_focus", chrome_active, prepare_search, "Prepare Chrome")
```

### Use Case 3: Smart Context Switching
```python
def window_changed(event_data):
    from session import SESSION
    title = event_data.get("window_title", "").lower()
    
    if "youtube" in title:
        SESSION["site"] = "youtube"
    elif "whatsapp" in title:
        SESSION["site"] = "whatsapp"
    elif "gmail" in title:
        SESSION["site"] = "gmail"

automation.register_task("window_focus", lambda e: True, window_changed, "Smart context")
```

---

## 📚 Quick Reference

### Event Types
- `"app_open"` - App detected as opened
- `"app_close"` - App detected as closed
- `"window_focus"` - Window focus changed
- `"file_created"` - File created (requires implementation)
- `"download_complete"` - Download finished (requires implementation)

### Event Data Structure

**app_open/app_close:**
```python
{
    "app": "chrome",  # App name
    "action": "open"  # or "close"
}
```

**window_focus:**
```python
{
    "window_title": "Google Chrome",
    "app": "chrome",
    "previous": "Notepad"
}
```

---

## 🚀 Ready to Use Right Now

These tasks are **already active** when you start FRIDAY:

1. ✅ **Auto-maximize Chrome** - `"open chrome"`
2. ✅ **Auto-focus Chrome** - Switch to Chrome window
3. ✅ **Auto-update context** - Switch windows
4. ✅ **Log window changes** - Check logs

**Just start FRIDAY and test them!**

---

## 💡 Tips

1. **Start simple** - Test with one task first
2. **Check logs** - Watch for `[AUTO TASK]` messages
3. **Use conditions** - Don't run tasks for every event
4. **Test thoroughly** - Auto-tasks can be disruptive
5. **Remove unwanted tasks** - Use `remove_task()` if needed

---

## 🎓 Next Steps

1. **Test pre-configured tasks** - Try the commands above
2. **Add custom tasks** - Edit `task_examples.py`
3. **Monitor logs** - Watch what's happening
4. **Customize** - Make tasks work for your workflow

**Happy automating! 🎉**

