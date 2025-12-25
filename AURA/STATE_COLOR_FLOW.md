# State and Color Flow Documentation

## State Flow

1. **Idle (GREEN)** → Starting state, default
2. **Listening (WHITE)** → When waiting for voice input
3. **Processing (RED)** → When processing command
4. **Speaking (BLUE)** → When speaking response
5. **Idle (GREEN)** → After speaking completes

## Backend State Updates

### Python Files:
- `main.py`: Calls `notify_listening()`, `notify_processing()`, `notify_idle()`
- `speaker.py`: Calls `notify_speaking()` when TTS starts, `notify_idle()` when TTS completes
- `react_overlay_bridge.py`: Handles all state update functions and broadcasts via WebSocket

### State Update Functions:
- `notify_listening()` → Updates state to "listening"
- `notify_processing()` → Updates state to "processing"
- `notify_speaking(text, duration)` → Updates state to "speaking" with text
- `notify_idle()` → Updates state to "idle" and clears text

## Frontend State Updates

### React Files:
- `useAssistantBridge.ts`: Receives WebSocket messages and updates state
- `AssistantOrb.tsx`: Uses state.state to determine colors via VideoAssistant component

### Color Mapping:
- `"idle"` → GREEN (hue-rotate(140deg))
- `"listening"` → WHITE (saturate(0), brightness(1.8))
- `"processing"` → RED (hue-rotate(-30deg))
- `"speaking"` → BLUE (hue-rotate(200deg))

## Verification

Check console logs for:
- `[BRIDGE] State updated to: <state>` - Backend state updates
- `[OVERLAY] State changed: <old> → <new>` - Frontend state changes
- `[VideoAssistant] State: <state>` - Color application

