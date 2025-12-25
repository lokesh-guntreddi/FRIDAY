# React Overlay Integration Guide

## ✅ Complete Implementation

A modern React-based animated overlay has been added to your FRIDAY desktop assistant. This overlay works **on top of** your existing Python UI - it does NOT replace it.

## 📁 Files Created

### React Overlay (`react_overlay/`)
- `package.json` - Dependencies and scripts
- `electron/main.js` - Electron window configuration
- `electron/preload.js` - Electron IPC bridge
- `src/components/AssistantOrb.tsx` - Main orb component with animations
- `src/hooks/useAssistantBridge.ts` - WebSocket connection hook
- `src/types/VoiceState.ts` - TypeScript types
- `vite.config.ts` - Vite build configuration
- `tsconfig.json` - TypeScript configuration

### Python Bridge
- `react_overlay_bridge.py` - WebSocket server for Python ↔ React communication

### Integration Points
- `main.py` - Starts bridge on startup
- `voice.py` - Sends voice recognition updates
- `speaker.py` - Sends speaking state updates

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# React/Node dependencies
cd react_overlay
npm install

# Python dependencies (in your venv)
pip install websockets
```

### 2. Start Python Backend

```bash
python main.py
```

The WebSocket bridge will start automatically on `ws://localhost:8765`

### 3. Start React Overlay

```bash
cd react_overlay
npm run electron:dev
```

## 🎨 Features

### Floating Orb
- **Always on top** - Stays visible over all windows
- **Draggable** - Move it anywhere on screen
- **Click-through** - Doesn't block clicks when idle
- **Default position** - Bottom-right corner

### State Animations
- **Idle** (Indigo): Soft breathing animation
- **Listening** (Green): Pulsing with waveform ring
- **Processing** (Amber): Rotating gradient ring
- **Speaking** (Blue): Waveform animation

### Voice Feedback
- Shows recognized text above orb
- Fades out after 2 seconds
- Smooth slide-up + blur animation

### Command Input
- Click orb to expand
- Type command and press Enter
- Click again or ESC to close
- Spring animations using Framer Motion

## 🔌 Communication Protocol

### Python → React (WebSocket)

```json
// State update
{
  "type": "state_update",
  "state": "listening",
  "recognized_text": null,
  "speaking_text": null
}

// Voice recognized
{
  "type": "voice_recognized",
  "text": "open chrome"
}

// Speaking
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

## 🎯 Integration Points

### Automatic Integration
The following functions are automatically called:

- `notify_listening()` - When FRIDAY starts listening (in `main.py`)
- `notify_processing()` - When processing a command (in `main.py`)
- `notify_speaking(text, duration)` - When speaking (in `speaker.py`)
- `notify_idle()` - When returning to idle (in `main.py`)
- `notify_voice_recognized(text)` - When voice is recognized (in `voice.py`)

### Manual Control

You can also manually control the overlay:

```python
from react_overlay_bridge import (
    notify_listening,
    notify_processing,
    notify_speaking,
    notify_idle,
    notify_voice_recognized
)

# Update overlay state
notify_listening()
notify_processing()
notify_speaking("Hello! How can I help?", duration=2.0)
notify_idle()
notify_voice_recognized("open chrome")
```

## 🎨 Customization

### Colors

Edit `react_overlay/src/components/AssistantOrb.tsx`:

```typescript
const getOrbColor = (state: VoiceState): string => {
  switch (state) {
    case 'idle': return '#6366f1';      // Change this
    case 'listening': return '#10b981';  // Change this
    case 'processing': return '#f59e0b'; // Change this
    case 'speaking': return '#3b82f6';   // Change this
  }
};
```

### Animations

Edit Framer Motion variants:

```typescript
const orbVariants = {
  idle: {
    scale: [1, 1.05, 1],  // Customize
    transition: {
      duration: 3,  // Customize
      repeat: Infinity
    }
  }
};
```

### Position

Edit `react_overlay/electron/main.js`:

```javascript
overlayWindow.setPosition(x, y);  // Custom position
```

## 🛠️ Development

### React Dev Server
```bash
npm run dev
```
Starts Vite dev server on `http://localhost:5173`

### Electron Dev Mode
```bash
npm run electron:dev
```
Starts React dev server + Electron

### Production Build
```bash
npm run build
npm run electron:build
```

## 📋 Requirements

- Node.js 18+
- Python 3.8+
- `websockets` Python package
- Electron 28+

## 🐛 Troubleshooting

### Overlay not showing
1. Check if Electron is running
2. Check if WebSocket server is running (port 8765)
3. Check browser console for errors

### WebSocket connection failed
1. Ensure Python bridge is running
2. Check port 8765 is not blocked
3. Verify `react_overlay_bridge.py` is imported in `main.py`

### Animations not smooth
1. Check if Framer Motion is installed
2. Verify React StrictMode is not causing double renders
3. Check browser performance

## ✅ Status

**All components are implemented and ready to use!**

- ✅ React overlay with Framer Motion animations
- ✅ Electron transparent window configuration
- ✅ WebSocket bridge for Python ↔ React communication
- ✅ Automatic state synchronization
- ✅ Voice feedback display
- ✅ Command input interface
- ✅ Integration with existing Python code

## 🎉 Next Steps

1. Install dependencies: `npm install` in `react_overlay/`
2. Install Python dependency: `pip install websockets`
3. Start Python backend: `python main.py`
4. Start React overlay: `npm run electron:dev` in `react_overlay/`
5. Test voice commands and watch the orb animate!

The overlay will automatically sync with your Python backend's state and provide beautiful visual feedback for all interactions.

