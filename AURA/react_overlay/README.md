# FRIDAY React Overlay

Modern animated overlay UI for FRIDAY desktop assistant using React + Electron + Framer Motion.

## Features

- ✨ **Floating Orb**: Always-on-top circular assistant interface
- 🎨 **State Animations**: Idle, listening, processing, speaking states
- 🎤 **Voice Feedback**: Shows recognized text with smooth animations
- ⌨️ **Command Input**: Expandable input field with spring animations
- 🔌 **Python Bridge**: WebSocket communication with Python backend
- 🎭 **Glassmorphism**: Modern transparent design

## Installation

```bash
cd react_overlay
npm install
```

## Development

```bash
# Start React dev server
npm run dev

# Start Electron (in another terminal)
npm run electron:dev
```

## Production Build

```bash
npm run build
npm run electron:build
```

## Python Integration

The overlay connects to Python via WebSocket on `ws://localhost:8765`.

Start the bridge in your Python code:

```python
from react_overlay_bridge import run_bridge, notify_listening, notify_speaking

# Start bridge
run_bridge()

# Update state from Python
notify_listening()
notify_speaking("Hello! How can I help?")
```

## Architecture

- **React**: UI components and state management
- **Framer Motion**: Smooth animations and transitions
- **Electron**: Transparent always-on-top window
- **WebSocket**: Real-time communication with Python

## Window Behavior

- Transparent background
- Frameless window
- Always on top
- Hidden from taskbar
- Click-through when idle
- Focusable when input is open

