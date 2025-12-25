# Troubleshooting Electron Overlay

If you don't see the Electron desktop window, follow these steps:

## Step 1: Check Dependencies

```bash
cd react_overlay
npm install
```

This installs all required dependencies including Electron.

## Step 2: Test Manual Launch

Try launching Electron manually to see any errors:

```bash
cd react_overlay
npm run electron:dev
```

You should see:
1. Vite dev server starting on `http://localhost:5173`
2. Electron window opening

## Step 3: Check Console Output

When you run `python main.py`, look for these messages:

```
[MAIN] React overlay bridge started on ws://localhost:8765
[MAIN] Launching Electron overlay...
[MAIN] Electron overlay process started (PID: xxxxx)
[MAIN] Electron window should appear shortly...
```

If you see errors, they will tell you what's wrong.

## Step 4: Common Issues

### Issue: "node_modules not found"
**Solution**: Run `cd react_overlay && npm install`

### Issue: "Electron process exited immediately"
**Solution**: 
1. Check if port 5173 is already in use
2. Check if Electron is already running
3. Try manual launch: `cd react_overlay && npm run electron:dev`

### Issue: "Window appears but is blank/white"
**Solution**: 
1. Check if Vite dev server is running (should be on port 5173)
2. Check Electron console (DevTools) for errors
3. Verify WebSocket connection to Python backend

### Issue: "Window doesn't appear at all"
**Solution**:
1. Check Task Manager for Electron processes
2. Try closing all Electron windows and restart
3. Check if window is off-screen (try Alt+Tab)

## Step 5: Manual Launch (If Auto-Launch Fails)

If automatic launch doesn't work, start manually:

**Terminal 1** (Python backend):
```bash
python main.py
```

**Terminal 2** (Electron overlay):
```bash
cd react_overlay
npm run electron:dev
```

## Step 6: Use Test Script

Run the test script to debug:

```bash
python test_electron_launch.py
```

This will:
- Check if directories exist
- Check if dependencies are installed
- Launch Electron with visible output
- Show any errors

## Expected Behavior

When working correctly:
1. Python starts and shows: `[MAIN] React overlay bridge started`
2. Electron launches automatically
3. Electron window appears (transparent, always on top)
4. Floating orb appears in bottom-right corner
5. WebSocket connects (check Electron console)

## Still Not Working?

1. **Check Python logs** for `[MAIN]` messages
2. **Check Electron console** (DevTools) for errors
3. **Verify ports**: 8765 (WebSocket), 5173 (Vite)
4. **Try manual launch** to see full error output

