# React Overlay Setup Guide

## Overview

This React overlay provides a modern, animated UI layer on top of your existing Python FRIDAY assistant. It does NOT replace the Python UI - it's a visual overlay that enhances the user experience.

## Architecture

```
Python Backend (main.py)
    ↓ WebSocket (ws://localhost:8765)
React Overlay (Electron)
    ↓ Visual Feedback
User
```

## Installation

### 1. Install Dependencies

```bash
cd react_overlay
npm install
```

### 2. Install Python WebSocket Dependency

```bash
# In your Python venv
pip install websockets
```

## Development

### Start React Dev Server

```bash
npm run dev
```

This starts Vite dev server on `http://localhost:5173`

### Start Electron (Development)

```bash
npm run electron:dev
```

This will:
1. Start React dev server
2. Wait for it to be ready
3. Launch Electron with the overlay

## Production Build

```bash
npm run build
npm run electron:build
```

## Python Integration

The Python backend automatically starts the WebSocket bridge when `main.py` runs.

### Manual Bridge Control

```python
from react_overlay_bridge import (
    notify_listening,
    notify_processing,
    notify_speaking,
    notify_idle,
    notify_voice_recognized
)

# Update overlay state
notify_listening()  # When waiting for voice
notify_processing()  # When processing command
notify_speaking("Hello!")  # When speaking
notify_idle()  # When ready
notify_voice_recognized("open chrome")  # When voice recognized
```

## Features

### 1. Floating Orb
- Always visible, always on top
- Draggable
- Default position: bottom-right
- Click-through when idle

### 2. State Animations
- **Idle**: Soft breathing animation
- **Listening**: Pulsing with waveform
- **Processing**: Rotating gradient
- **Speaking**: Waveform animation

### 3. Voice Feedback
- Shows recognized text above orb
- Fades out after 2 seconds
- Smooth animations

### 4. Command Input
- Click orb to expand
- Type command and press Enter
- Click again or ESC to close

## Window Configuration

The Electron window is configured for:
- Transparent background
- Frameless
- Always on top
- Hidden from taskbar
- Click-through when idle
- Focusable when input is open

## Communication Protocol

### Python → React (WebSocket)

```json
{
  "type": "state_update",
  "state": "listening",
  "recognized_text": null,
  "speaking_text": null
}

{
  "type": "voice_recognized",
  "text": "open chrome"
}

{
  "type": "speaking",
  "text": "Opening Chrome",
  "duration": 2.0
}
```

### React → Python (WebSocket)

```json
{
  "type": "command",
  "command": "open chrome"
}
```

## Customization

### Colors

Edit `AssistantOrb.tsx`:

```typescript
const getOrbColor = (state: VoiceState): string => {
  switch (state) {
    case 'idle': return '#6366f1';      // Your color
    case 'listening': return '#10b981';  // Your color
    // ...
  }
};
```

### Animations

Edit Framer Motion variants in `AssistantOrb.tsx`:

```typescript
const orbVariants = {
  idle: {
    scale: [1, 1.05, 1],
    // Customize animation
  }
};
```

### Position

Edit `electron/main.js`:

```javascript
overlayWindow.setPosition(x, y);  // Custom position
```

## Troubleshooting

### Overlay not showing
- Check if Electron is running
- Check if WebSocket server is running (port 8765)
- Check browser console for errors

### WebSocket connection failed
- Ensure Python bridge is running
- Check port 8765 is not blocked
- Verify `react_overlay_bridge.py` is imported in `main.py`

### Animations not smooth
- Check if Framer Motion is installed
- Verify React StrictMode is not causing double renders
- Check browser performance

## Next Steps

1. Install dependencies: `npm install`
2. Start Python backend: `python main.py`
3. Start React overlay: `npm run electron:dev`
4. Test voice commands and watch the orb animate!

