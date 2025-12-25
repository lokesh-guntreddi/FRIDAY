# Live Control System - Semantic-First Automation

## 🎯 Purpose

Integrate a live, reliable tracking & control system that:
- Browser automation works near-100% reliably
- Desktop apps work via semantic OS signals
- OCR is used only when no other signal exists
- FRIDAY reacts live without polling screenshots
- CPU usage stays low
- System is debuggable and stable

## 🧩 Master Decision Hierarchy (MANDATORY)

Every action MUST follow this order:

```
1. Browser DOM / CDP control
2. OS Accessibility (Windows UI Automation)
3. System events (focus, files, app lifecycle)
4. Vision / OCR (ON-DEMAND ONLY)
```

**Any deviation from this is a bug.**

## 🏗️ Architecture (`live_control/`)

### 1. Browser Live Control (`browser_live_control.py`)
**Purpose**: Full, deterministic browser control

**Features**:
- Uses Playwright or Chrome DevTools Protocol
- Tracks live: active tab, URL, DOM changes, buttons, inputs, forms, downloads
- Executes actions via DOM selectors, not clicks
- Verifies actions via DOM mutation

**Rules**:
- If target is browser → **NEVER use OCR**
- If element exists in DOM → use DOM
- Verify actions via DOM mutation

**Methods**:
- `execute(action)` → Execute browser action
- `get_state()` → Get current browser state
- `find_element(selector)` → Find element in DOM
- `verify_action(action)` → Verify via DOM mutation

### 2. Desktop Live Control (`desktop_live_control.py`)
**Purpose**: Reliable desktop automation without vision

**Features**:
- Uses Windows UI Automation (UIA)
- Tracks live: active app, window title, control tree
- Performs actions semantically (invoke, set_text, focus)
- Prefers keyboard shortcuts when available

**Rules**:
- If UIA control exists → **NEVER use OCR**
- Keyboard shortcuts preferred when available

**Methods**:
- `execute(action)` → Execute desktop action
- `get_state()` → Get current desktop state
- `verify_action(action)` → Verify via UIA state

### 3. System Event Tracker (`system_event_tracker.py`)
**Purpose**: React without polling

**Features**:
- Event-driven only (no polling loops)
- Tracks: app open/close, window focus change, file creation/deletion, download completion
- Low-frequency checks (every 2-5 seconds)
- No screenshots

**Rules**:
- Event-driven only
- No polling loops
- No screenshots

**Methods**:
- `subscribe(event_type, callback)` → Subscribe to events
- `start()` → Start event tracking
- `stop()` → Stop event tracking
- `get_current_state()` → Get system state snapshot

### 4. Vision Fallback (`vision_fallback.py`)
**Purpose**: Handle what cannot be accessed semantically

**Allowed ONLY when**:
- No DOM available
- No UIA available
- Canvas / video / game / remote desktop
- Explicit "analyze screen" command

**Rules**:
- OCR is **on-demand**, never continuous
- OCR cannot execute actions alone
- OCR only suggests targets
- Must be verified by state change
- Cooldown: 2 seconds minimum between OCR calls

**Methods**:
- `locate(text, context)` → Locate element via OCR
- `should_use_vision(environment, action)` → Check if vision should be used
- `verify_vision_action(action, before_state, after_state)` → Verify OCR action

### 5. Smart Action (`smart_action.py`)
**Purpose**: Master decision hierarchy orchestrator

**Features**:
- Implements master decision hierarchy
- Routes actions to appropriate controller
- Verifies all actions
- Logs method used and verification result

**Methods**:
- `execute(action, context)` → Execute action following hierarchy
- Returns: `(success, message, method_used)`

## 🔄 Integration Flow

```
User Command
    ↓
Intent Extraction (UNCHANGED)
    ↓
Live Control Layer (NEW)
    ├─ Identify Environment (Browser/Desktop/System)
    ├─ Smart Action Execute
    │   ├─ Browser → DOM/CDP
    │   ├─ Desktop → UIA/Keyboard
    │   ├─ System → Events
    │   └─ Vision → OCR (fallback only)
    ├─ Verify Action
    └─ Log Method Used
    ↓
Existing Execution (UNCHANGED - FALLBACK)
    ↓
Response
```

## 🖱️ Smart Click Integration

`smart_click()` now uses live control first:

```python
smart_click(target, context, use_live_control=True)
```

**Flow**:
1. Try `SmartAction.execute()` (live control)
2. If fails → Try legacy tiered click engine
3. Legacy: DOM → UIA → Vision

## ✅ Safety Guarantees

1. **All existing commands work unchanged**
2. **Live control is optional** - system works without it
3. **Graceful fallback** - if live control fails, use legacy methods
4. **No continuous polling** - event-driven only
5. **Low CPU usage** - checks every 2-5 seconds, not continuous
6. **Vision is last resort** - only when semantic methods fail

## 📊 Logging

All live control logs with `[LIVE CONTROL]` prefix:
- `Environment: BROWSER | Action: click | Target: send`
- `✅ Method: Browser DOM | Verification: SUCCESS`
- `⚠️ Method: Desktop UIA | Verification: FAILED`
- `✅ Method: Vision OCR | Confidence: 0.85`
- `❌ All methods failed for click: send`

## 🎯 Example Flows

### Example 1: Browser Click ("click send")

```
1. Identify Environment: BROWSER
2. Smart Action: Try Browser DOM
3. Browser Controller: Execute via keyboard (Enter)
4. Verify: Check DOM/state change
5. Result: ✅ Method: Browser DOM | Verification: SUCCESS
```

### Example 2: Desktop Click ("click save")

```
1. Identify Environment: DESKTOP
2. Smart Action: Try Desktop UIA
3. Desktop Controller: Execute via keyboard (Ctrl+S)
4. Verify: Check UIA state change
5. Result: ✅ Method: Desktop UIA | Verification: SUCCESS
```

### Example 3: Vision Fallback ("click custom button")

```
1. Identify Environment: DESKTOP
2. Smart Action: Try Desktop UIA → FAILED
3. Smart Action: Try Keyboard → FAILED
4. Vision Fallback: Check if should use vision → YES
5. Vision: Locate element via OCR (on-demand)
6. Vision: Click at coordinates
7. Verify: Check state change
8. Result: ✅ Method: Vision OCR | Confidence: 0.75
```

## ⚡ Performance Rules

- ❌ **No screenshot polling**
- ❌ **No live OCR loops**
- ❌ **No high-frequency timers**
- ✅ **Event-driven only**
- ✅ **OCR only on demand**
- ✅ **System tracker: 2-5 second intervals**

## 🛑 Fail-Safe Policy

**If ANY new logic:**
- is uncertain
- increases CPU usage
- risks wrong action

→ **Immediately fall back to original FRIDAY behavior**

**Stability > Intelligence > Coverage**

## 🎯 Expected Result

After integration:
- ✅ Browser automation is near-perfect
- ✅ Desktop automation is stable & semantic
- ✅ OCR is rare, controlled, and safe
- ✅ FRIDAY tracks live state without heavy polling
- ✅ Users can trust actions
- ✅ System runs all day without lag

