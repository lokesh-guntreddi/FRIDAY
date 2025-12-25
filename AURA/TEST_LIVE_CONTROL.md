# Test Commands for Live Control Integration

## 🎯 Purpose

These commands test the live control system to verify:

- Browser automation uses DOM/keyboard (not OCR)
- Desktop automation uses UIA/keyboard (not OCR)
- System events are tracked
- Vision is only used as fallback
- Master decision hierarchy is followed

## 📊 What to Check in Logs

Look for these log patterns:

- `[LIVE CONTROL] Environment: BROWSER | Action: click | Target: send`
- `✅ Method: Browser DOM | Verification: SUCCESS`
- `✅ Method: Desktop UIA | Verification: SUCCESS`
- `✅ Method: Keyboard Shortcut | Key: ctrl+s`
- `✅ Method: Vision OCR | Confidence: 0.75` (only as fallback)
- `[LIVE CONTROL] CPU Safe: Yes`

---

## 🌐 Browser Live Control Tests

### Test 1: Browser Click (Should use keyboard/DOM)

```
Command: "click send"
Expected: Uses Enter key or DOM method
Log: ✅ Method: Browser DOM or Keyboard
```

### Test 2: Browser Search (Should use keyboard)

```
Command: "open chrome and search python"
Expected: Uses Ctrl+L to focus address bar
Log: ✅ Method: Browser DOM
```

### Test 3: Browser Navigation (Should use keyboard)

```
Command: "open chrome and search youtube.com"
Expected: Uses Ctrl+L, types URL, presses Enter
Log: ✅ Method: Browser DOM
```

### Test 4: YouTube Controls (Should use keyboard shortcuts)

```
Command: "play video"
Expected: Uses spacebar or 'k' key
Log: ✅ Method: Browser DOM or Keyboard
```

### Test 5: Browser Tab Management

```
Command: "open chrome and search github"
Then: "close tab"
Expected: Uses Ctrl+W
Log: ✅ Method: Keyboard Shortcut
```

---

## 🖥️ Desktop Live Control Tests

### Test 6: Desktop App Click (Should use UIA/keyboard)

```
Command: "open notepad"
Then: "click save"
Expected: Uses Ctrl+S keyboard shortcut
Log: ✅ Method: Desktop UIA or Keyboard Shortcut
```

### Test 7: Desktop App Type

```
Command: "open notepad"
Then: "type hello world"
Expected: Types directly (no OCR)
Log: ✅ Method: Desktop UIA or Keyboard
```

### Test 8: Desktop App Close

```
Command: "open calculator"
Then: "close it"
Expected: Uses Ctrl+W or Alt+F4
Log: ✅ Method: Desktop UIA or Keyboard
```

### Test 9: File Operations

```
Command: "open notepad"
Then: "type test"
Then: "click save"
Expected: Uses Ctrl+S
Log: ✅ Method: Keyboard Shortcut
```

---

## 🔄 System Event Tracking Tests

### Test 10: App Lifecycle Tracking

```
Command: "open chrome"
Expected: System tracker detects app open
Log: [SYSTEM TRACKER] App opened: chrome
```

### Test 11: Window Focus Tracking

```
Command: "open chrome"
Then: "open notepad"
Expected: System tracker detects focus change
Log: [SYSTEM TRACKER] Window focus: Notepad
```

### Test 12: Multiple App Tracking

```
Command: "open chrome"
Then: "open notepad"
Then: "open calculator"
Expected: System tracker maintains app list
Log: [SYSTEM TRACKER] Running apps: chrome, notepad, calculator
```

---

## 👁️ Vision Fallback Tests (Should be rare)

### Test 13: Custom Button (No semantic method)

```
Command: "click [custom button name that doesn't have keyboard shortcut]"
Expected: Only uses vision if DOM/UIA/keyboard all fail
Log: ✅ Method: Vision OCR | Confidence: 0.75+
Note: This should be the LAST method tried
```

### Test 14: Explicit Analyze Screen

```
Command: "analyze screen"
Expected: Uses vision (explicit command)
Log: ✅ Method: Vision OCR
```

### Test 15: Canvas/Game (No UIA available)

```
Command: "click [element in game/canvas app]"
Expected: Uses vision (no semantic access)
Log: ✅ Method: Vision OCR
Note: Only if UIA/DOM/keyboard all fail
```

---

## 🧪 Master Decision Hierarchy Tests

### Test 16: Browser Priority (DOM first)

```
Command: "open chrome and search github"
Then: "click search"
Expected: Uses DOM/keyboard, NOT vision
Log: ✅ Method: Browser DOM
Log: Should NOT see: Method: Vision OCR
```

### Test 17: Desktop Priority (UIA first)

```
Command: "open notepad"
Then: "click file"
Expected: Uses UIA/keyboard, NOT vision
Log: ✅ Method: Desktop UIA or Keyboard
Log: Should NOT see: Method: Vision OCR
```

### Test 18: Fallback Chain

```
Command: "click [element that doesn't exist]"
Expected: Tries: DOM → UIA → Keyboard → Vision
Log: Shows all methods attempted
Log: Final: ❌ All methods failed (if truly not found)
```

---

## ⚡ Performance Tests

### Test 19: No Continuous Polling

```
Command: "open chrome"
Expected: System tracker checks every 2-5 seconds (not continuous)
Log: Check timestamps - should be spaced out
CPU: Should stay low
```

### Test 20: OCR Cooldown

```
Command: "analyze screen"
Then immediately: "analyze screen"
Expected: Second call respects 2-second cooldown
Log: [VISION FALLBACK] OCR cooldown active, skipping
```

### Test 21: Event-Driven Tracking

```
Command: "open chrome"
Expected: System tracker detects change without polling
Log: [SYSTEM TRACKER] App opened: chrome
Note: Should be event-driven, not continuous polling
```

---

## 🔍 Verification Tests

### Test 22: Action Verification

```
Command: "click send"
Expected: Verifies action succeeded
Log: ✅ Method: Browser DOM | Verification: SUCCESS
```

### Test 23: State Change Detection

```
Command: "open chrome and search youtube.com"
Expected: Detects URL change
Log: ✅ Verified: URL changed
```

### Test 24: Window Change Detection

```
Command: "open notepad"
Expected: Detects window title change
Log: ✅ Verified: Window title changed
```

---

## 📝 Expected Log Patterns

### ✅ Success Pattern (Browser)

```
[LIVE CONTROL] Environment: BROWSER | Action: click | Target: send
[SMART CLICK] ✅ Live control succeeded: browser_dom
[LIVE CONTROL] ✅ Method: Browser DOM | Verification: SUCCESS
[LIVE CONTROL] CPU Safe: Yes
```

### ✅ Success Pattern (Desktop)

```
[LIVE CONTROL] Environment: DESKTOP | Action: click | Target: save
[SMART CLICK] ✅ Live control succeeded: desktop_uia
[LIVE CONTROL] ✅ Method: Desktop UIA | Verification: SUCCESS
[LIVE CONTROL] CPU Safe: Yes
```

### ✅ Success Pattern (Keyboard)

```
[LIVE CONTROL] Environment: DESKTOP | Action: click | Target: save
[DESKTOP CONTROL] ✅ Executed via keyboard: ctrl+s
[LIVE CONTROL] ✅ Method: Keyboard Shortcut | Key: ctrl+s
```

### ⚠️ Fallback Pattern (Vision)

```
[LIVE CONTROL] Environment: DESKTOP | Action: click | Target: custom_button
[DESKTOP CONTROL] No semantic method for custom_button
[VISION FALLBACK] 🔍 OCR locate: 'custom_button' (on-demand)
[LIVE CONTROL] ✅ Method: Vision OCR | Confidence: 0.75
```

### ❌ Failure Pattern

```
[LIVE CONTROL] Environment: DESKTOP | Action: click | Target: nonexistent
[DESKTOP CONTROL] No semantic method for nonexistent
[VISION FALLBACK] No good match found for 'nonexistent'
[LIVE CONTROL] ❌ All methods failed for click: nonexistent
```

---

## 🎯 Quick Test Sequence

Run these in order to verify full integration:

1. **Browser Test**: `"open chrome and search python"` → Should use DOM/keyboard
2. **Desktop Test**: `"open notepad"` → `"click save"` → Should use keyboard (Ctrl+S)
3. **System Tracking**: `"open calculator"` → Should detect app open
4. **Vision Fallback**: `"click [custom element]"` → Should only use vision if others fail
5. **Performance**: Check CPU usage stays low during all tests

---

## 🚨 Red Flags (Should NOT see)

- ❌ `Method: Vision OCR` for browser actions
- ❌ Continuous OCR polling (should be on-demand only)
- ❌ High CPU usage from system tracker
- ❌ Vision used before DOM/UIA/keyboard
- ❌ No verification after actions
- ❌ Continuous screenshot polling

---

## ✅ Success Indicators

- ✅ Browser actions use DOM/keyboard
- ✅ Desktop actions use UIA/keyboard
- ✅ Vision only used as last resort
- ✅ System tracker is event-driven (2-5 second intervals)
- ✅ All actions are verified
- ✅ CPU usage stays low
- ✅ Logs show correct method hierarchy

---

## 📊 Test Checklist

- [ ] Browser click uses DOM/keyboard (not vision)
- [ ] Desktop click uses UIA/keyboard (not vision)
- [ ] System tracker detects app open/close
- [ ] System tracker detects window focus change
- [ ] Vision only used when semantic methods fail
- [ ] OCR has cooldown (2 seconds minimum)
- [ ] No continuous polling
- [ ] CPU usage stays low
- [ ] All actions are verified
- [ ] Logs show correct method hierarchy

---

## 🔧 Debugging Tips

If tests fail:

1. **Check logs** for `[LIVE CONTROL]` entries
2. **Verify environment detection** - should show BROWSER/DESKTOP/SYSTEM
3. **Check method used** - should follow hierarchy
4. **Verify CPU usage** - should not spike
5. **Check vision usage** - should be rare, not common
6. **Verify fallback** - if live control fails, should use legacy methods

---

## 📝 Notes

- All commands should work even if live control fails (graceful fallback)
- Vision should be the LAST method tried, not the first
- System tracker should be lightweight (2-5 second checks)
- Browser actions should NEVER use vision
- Desktop actions should prefer UIA/keyboard over vision
