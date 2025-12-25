# GUI Mode Guide

FRIDAY has two UI options:

## 1. Python GUI (Tkinter) - Default
The existing Python Tkinter GUI (`modern_gui.py`) - a floating circular button.

**To use:** Just run `python main.py` (default behavior)

## 2. React Overlay (Electron) - Modern
The new React-based animated overlay with Framer Motion.

**To use:**
1. Start Python backend: `python main.py`
2. In another terminal: `cd react_overlay && npm run electron:dev`

## 3. Both Together
You can run both UIs simultaneously - they both connect to the same Python backend.

## Disable Python GUI (Use React Overlay Only)

### Option A: Environment Variable
```bash
# Windows PowerShell
$env:USE_PYTHON_GUI="false"
python main.py

# Windows CMD
set USE_PYTHON_GUI=false
python main.py

# Linux/Mac
USE_PYTHON_GUI=false python main.py
```

### Option B: Modify main.py
Change line in `main.py`:
```python
USE_PYTHON_GUI = False  # Set to False to disable Python GUI
```

## Current Behavior

- **Default**: Python GUI shows up when you run `python main.py`
- **React Overlay**: Must be started separately with `npm run electron:dev`
- **Both**: Can run simultaneously (they share the same backend)

## Recommendation

- **Development**: Use React Overlay only (disable Python GUI)
- **Production**: Choose one based on your preference
- **Testing**: Run both to compare

