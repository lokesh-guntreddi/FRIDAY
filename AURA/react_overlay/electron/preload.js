const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  // Window control
  setClickable: (clickable) => ipcRenderer.send('set-clickable', clickable),
  setIgnoreMouseEvents: (ignore, options) => ipcRenderer.send('set-ignore-mouse-events', ignore, options),
  
  // Assistant state
  getAssistantState: () => ipcRenderer.invoke('get-assistant-state'),
  
  // Command sending
  sendCommand: (command) => ipcRenderer.send('send-command', command),
  
  // State updates from Python
  onStateUpdate: (callback) => {
    ipcRenderer.on('state-update', (event, state) => callback(state));
  },
  
  // Voice recognition updates
  onVoiceRecognized: (callback) => {
    ipcRenderer.on('voice-recognized', (event, text) => callback(text));
  },
  
  // TTS updates
  onSpeaking: (callback) => {
    ipcRenderer.on('speaking', (event, text) => callback(text));
  }
});

