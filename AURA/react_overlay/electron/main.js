const { app, BrowserWindow, ipcMain, screen } = require('electron');
const path = require('path');

let overlayWindow = null;
let pythonProcess = null;

function createOverlayWindow() {
  const primaryDisplay = screen.getPrimaryDisplay();
  const { width, height } = primaryDisplay.workAreaSize;
  
  overlayWindow = new BrowserWindow({
    width: width,
    height: height,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    skipTaskbar: true,
    resizable: false,
    focusable: true, // Allow focus for interactions
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    show: false, // Don't show until ready
    x: 0,
    y: 0
  });
  
  console.log('[ELECTRON] Window created:', { width, height });

  // Load React app
  // In development, always use dev server (check if not packaged)
  const isDev = !app.isPackaged;
  
  if (isDev) {
    const devUrl = 'http://localhost:5173';
    console.log('[ELECTRON] Loading from dev server:', devUrl);
    
    overlayWindow.loadURL(devUrl).catch(err => {
      console.error('[ELECTRON] Failed to load dev server, retrying...', err);
      // Retry after a short delay
      setTimeout(() => {
        overlayWindow.loadURL(devUrl);
      }, 2000);
    });
    
    // Show window immediately (don't wait for content to load)
    // This ensures the window is visible even if React takes time to load
    setTimeout(() => {
      if (overlayWindow && !overlayWindow.isDestroyed()) {
        console.log('[ELECTRON] Showing window immediately...');
        overlayWindow.show();
        overlayWindow.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });
        overlayWindow.moveTop();
      }
    }, 500);
    
    // Show window on dom-ready (earlier event - fires before did-finish-load)
    overlayWindow.webContents.once('dom-ready', () => {
      console.log('[ELECTRON] DOM ready, ensuring window is visible...');
      if (overlayWindow && !overlayWindow.isDestroyed()) {
        overlayWindow.show();
        overlayWindow.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });
        overlayWindow.moveTop();
      }
    });
    
    // Show window when ready (dev tools disabled for cleaner UI)
    overlayWindow.webContents.once('did-finish-load', () => {
      console.log('[ELECTRON] React app loaded, ensuring window is visible...');
      if (overlayWindow && !overlayWindow.isDestroyed()) {
        overlayWindow.show();
        overlayWindow.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });
        overlayWindow.moveTop();
        overlayWindow.focus();
        console.log('[ELECTRON] Window should now be visible');
        console.log('[ELECTRON] Window bounds:', overlayWindow.getBounds());
        console.log('[ELECTRON] Window is visible:', overlayWindow.isVisible());
      }
      // DevTools disabled - press F12 to open manually if needed
    });
    
    // Fallback: Show window after timeout even if load fails
    setTimeout(() => {
      if (overlayWindow && !overlayWindow.isVisible()) {
        console.log('[ELECTRON] Fallback: Showing window after timeout');
        overlayWindow.show();
        overlayWindow.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });
        overlayWindow.moveTop();
      }
    }, 5000);
    
    // Handle load failures
    overlayWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription, validatedURL) => {
      console.log(`[ELECTRON] Load failed: ${errorCode} - ${errorDescription}`);
      if (errorCode === -106 || errorCode === -105) {
        // ERR_INTERNET_DISCONNECTED or ERR_NAME_NOT_RESOLVED
        console.log('[ELECTRON] Dev server not ready, retrying in 2 seconds...');
        setTimeout(() => {
          overlayWindow.loadURL(devUrl);
        }, 2000);
      }
    });
  } else {
    overlayWindow.loadFile(path.join(__dirname, '../dist/index.html'));
    overlayWindow.webContents.once('did-finish-load', () => {
      console.log('[ELECTRON] Production build loaded, showing window...');
      overlayWindow.show();
      overlayWindow.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });
      overlayWindow.moveTop();
    });
  }

  // Position at top-left (full screen overlay)
  overlayWindow.setPosition(0, 0);
  console.log('[ELECTRON] Window positioned at:', { x: 0, y: 0 });

  // Make window click-through by default (only box is clickable)
  overlayWindow.setIgnoreMouseEvents(true, { forward: true });
  overlayWindow.setFocusable(false);

  // Handle window focus for input and drag
  ipcMain.on('set-clickable', (event, clickable) => {
    if (clickable) {
      // Enable mouse events when input is open or when dragging
      overlayWindow.setIgnoreMouseEvents(false);
      overlayWindow.setFocusable(true);
      overlayWindow.focus();
    } else {
      // Keep window interactive for dragging even when input is closed
      overlayWindow.setIgnoreMouseEvents(false);
      overlayWindow.setFocusable(true);
    }
  });

  // Handle setIgnoreMouseEvents for click-through behavior
  ipcMain.on('set-ignore-mouse-events', (event, ignore, options) => {
    if (overlayWindow && !overlayWindow.isDestroyed()) {
      overlayWindow.setIgnoreMouseEvents(ignore, options || {});
    }
  });

  // Handle window drag
  let isDragging = false;
  overlayWindow.webContents.on('will-attach-webview', () => {
    // Prevent drag when input is open
  });

  overlayWindow.on('closed', () => {
    overlayWindow = null;
  });
}

// IPC handlers for Python communication
ipcMain.handle('get-assistant-state', async () => {
  // Request state from Python backend
  return { state: 'idle' };
});

ipcMain.on('send-command', (event, command) => {
  // Send command to Python backend via WebSocket/HTTP
  // This will be handled by the bridge
});

app.whenReady().then(() => {
  console.log('[ELECTRON] App ready, creating window...');
  createOverlayWindow();
  
  // Debug: Log window state after a delay
  setTimeout(() => {
    if (overlayWindow) {
      console.log('[ELECTRON] Window state:', {
        isVisible: overlayWindow.isVisible(),
        isDestroyed: overlayWindow.isDestroyed(),
        bounds: overlayWindow.getBounds(),
        isFocused: overlayWindow.isFocused()
      });
    } else {
      console.error('[ELECTRON] Window is null!');
    }
  }, 3000);

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      console.log('[ELECTRON] No windows, creating new one...');
      createOverlayWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

