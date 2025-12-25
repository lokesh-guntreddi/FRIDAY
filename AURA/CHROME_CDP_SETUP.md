# Chrome CDP Setup for DOM Detection

To enable DOM-based form detection, Chrome needs to be launched with remote debugging enabled.

## Option 1: Launch Chrome with Remote Debugging (Recommended)

### Windows (PowerShell):

```powershell
# Close existing Chrome instances first
Stop-Process -Name chrome -Force -ErrorAction SilentlyContinue

# Launch Chrome with remote debugging on port 9222
Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" -ArgumentList "--remote-debugging-port=9222"
```

### Windows (Command Prompt):

```cmd
taskkill /F /IM chrome.exe
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
```

### Create a Shortcut:

1. Right-click on Chrome shortcut → Properties
2. In "Target" field, add `--remote-debugging-port=9222` at the end
3. Example: `"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222`

## Option 2: Auto-Launch Chrome with CDP (Future Enhancement)

We can modify `app_launcher.py` to automatically launch Chrome with remote debugging when needed.

## Verification

After launching Chrome with remote debugging, you can verify it's working:

1. Open Chrome
2. Navigate to: `http://localhost:9222/json`
3. You should see a JSON response with browser information

## Notes

- Chrome must be launched with `--remote-debugging-port=9222` for DOM detection to work
- If Chrome is not launched with this flag, form detection will fall back to OCR
- The port 9222 is the default CDP port for Chrome
- Edge uses port 9223 by default

Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" `
-ArgumentList "--remote-debugging-port=9222 --remote-debugging-address=127.0.0.1 --user-data-dir=C:\cdp-profile"

Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" `
-ArgumentList '--profile-directory="Profile 13" --remote-debugging-port=9222'

netstat -ano | findstr 9222
listening
