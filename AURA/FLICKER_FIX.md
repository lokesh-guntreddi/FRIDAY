# Flickering Fix - Duplicate State Updates

## Problem
UI was flickering due to duplicate `state_update` messages being sent via WebSocket, causing unnecessary re-renders in React.

## Root Causes
1. **Duplicate State Updates**: Same state being sent multiple times
2. **No Message-Level Deduplication**: Messages queued multiple times
3. **Race Conditions**: Multiple threads calling `update_state` simultaneously
4. **Null/None Comparison Issues**: State comparison not handling null properly

## Solutions Implemented

### 1. State-Level Deduplication
- Added `_last_sent_state` to track last broadcast state
- Thread-safe comparison using `_state_lock`
- Normalizes None/null values for proper comparison
- Only broadcasts if state actually changed

### 2. Message Queue-Level Deduplication
- Added `_last_queued_message` to track last queued message
- Creates hash of message content for comparison
- Prevents duplicate messages from being queued
- Thread-safe using `_queue_lock`

### 3. Improved State Comparison
- Normalizes None values before comparison
- Uses `.get()` for safe dictionary access
- Compares all three fields: state, recognized_text, speaking_text

### 4. React Component Optimization
- Added state change detection in `useAssistantBridge`
- Only updates React state if values actually changed
- Prevents unnecessary re-renders

## Code Changes

### `react_overlay_bridge.py`
```python
# State-level deduplication
with _state_lock:
    state_changed = (
        _last_sent_state.get("state") != state or
        last_recognized != normalized_recognized or
        last_speaking != normalized_speaking
    )
    if not state_changed:
        return  # Skip duplicate

# Message queue-level deduplication
with _queue_lock:
    message_key = json.dumps(message_dict, sort_keys=True)
    if _last_queued_message == message_key:
        return  # Skip duplicate
```

### `useAssistantBridge.ts`
```typescript
// Only update if state actually changed
setState((prev) => {
  if (prev.state === data.state && 
      prev.recognizedText === data.recognized_text &&
      prev.speakingText === data.speaking_text) {
    return prev; // No change, don't update
  }
  return { ...prev, ... };
});
```

## Expected Behavior

### Before Fix
❌ Duplicate `state_update` messages in logs  
❌ UI flickering on state changes  
❌ Unnecessary re-renders  
❌ Rapid state transitions causing visual glitches  

### After Fix
✅ Single `state_update` message per state change  
✅ Smooth UI transitions  
✅ Minimal re-renders  
✅ Stable, flicker-free UI  

## Testing

To verify the fix:
1. Watch terminal logs - should see single `state_update` messages
2. Watch UI - should transition smoothly without flickering
3. State changes should be immediate but stable

The duplicate messages at lines 515-516 and 522-523 should no longer appear! 🎉

