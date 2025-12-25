import React, { useEffect, useState, useCallback } from "react";
import type { AssistantState, VoiceState } from "../types/VoiceState";

// WebSocket connection to Python backend
const WS_URL = "ws://localhost:8765";

export function useAssistantBridge() {
  const [state, setState] = useState<AssistantState>({
    state: "idle",
    isInputOpen: false,
  });
  const [ws, setWs] = useState<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const reconnectTimeoutRef = React.useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    let websocket: WebSocket | null = null;
    let reconnectAttempts = 0;
    const maxReconnectAttempts = 10;

    const connect = () => {
      try {
        console.log("[OVERLAY] Attempting to connect to Python backend...");
        websocket = new WebSocket(WS_URL);

        websocket.onopen = () => {
          console.log("[OVERLAY] ✓ Connected to Python backend");
          setWs(websocket);
          setIsConnected(true);
          reconnectAttempts = 0;
        };

        websocket.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);

            switch (data.type) {
              case "state_update":
                // Only update state if it actually changed (prevent glitching)
                setState((prev) => {
                  // Normalize null/undefined for comparison
                  const prevRecognized = prev.recognizedText ?? null;
                  const prevSpeaking = prev.speakingText ?? null;
                  const newRecognized = data.recognized_text ?? null;
                  const newSpeaking = data.speaking_text ?? null;
                  
                  // Deep comparison to prevent unnecessary updates
                  const stateChanged = prev.state !== data.state;
                  const recognizedChanged = prevRecognized !== newRecognized;
                  const speakingChanged = prevSpeaking !== newSpeaking;
                  
                  // Log state changes for debugging
                  if (stateChanged) {
                    console.log(`[OVERLAY] State changed: ${prev.state} → ${data.state}`);
                  }
                  
                  // If nothing changed, return previous state (no re-render)
                  if (!stateChanged && !recognizedChanged && !speakingChanged) {
                    return prev;
                  }
                  
                  // If state is changing to idle, clear speaking text
                  const newState: AssistantState = {
                    ...prev,
                    ...(stateChanged && { state: data.state as VoiceState }),
                    ...(recognizedChanged && { recognizedText: newRecognized || undefined }),
                    ...(speakingChanged && { speakingText: newSpeaking || undefined }),
                  };
                  
                  // Clear speaking text when transitioning to idle
                  if (data.state === "idle") {
                    newState.speakingText = undefined;
                    newState.recognizedText = undefined;
                    console.log("[OVERLAY] State reset to idle, cleared speaking text");
                  }
                  
                  return newState;
                });
                break;

              case "voice_recognized":
                setState((prev) => ({
                  ...prev,
                  recognizedText: data.text,
                  state: "processing",
                }));
                // Clear after 2 seconds
                setTimeout(() => {
                  setState((prev) => ({
                    ...prev,
                    recognizedText: undefined,
                  }));
                }, 2000);
                break;

              case "speaking":
                // Only update if text actually changed (prevent glitching)
                setState((prev) => {
                  const newText = data.text || "";
                  // If text is the same, don't update (prevent re-renders)
                  if (prev.speakingText === newText && prev.state === "speaking") {
                    return prev;
                  }
                  console.log(`[OVERLAY] Speaking state set with text: "${newText.substring(0, 50)}..."`);
                  return {
                    ...prev,
                    speakingText: newText,
                    state: "speaking",
                  };
                });
                // Don't use timeout here - let backend notify_idle() handle the state reset
                // This ensures proper synchronization with actual TTS completion
                break;

              case "speaking_batch":
                // Handle batched text updates for synchronized display
                setState((prev) => ({
                  ...prev,
                  speakingText: data.text,
                  state: "speaking",
                }));
                break;

              case "response":
                // Response from command - set as speaking text
                setState((prev) => {
                  const newText = data.text || "";
                  if (prev.speakingText === newText && prev.state === "speaking") {
                    return prev; // No change
                  }
                  return {
                    ...prev,
                    speakingText: newText,
                    state: "speaking",
                  };
                });
                break;
            }
          } catch (error) {
            console.error("[OVERLAY] Error parsing WebSocket message:", error);
          }
        };

        websocket.onerror = (error) => {
          console.error("[OVERLAY] WebSocket error:", error);
          setIsConnected(false);
        };

        websocket.onclose = () => {
          console.log("[OVERLAY] WebSocket closed");
          setWs(null);
          setIsConnected(false);

          // Reconnect with exponential backoff
          if (reconnectAttempts < maxReconnectAttempts) {
            const delay = Math.min(
              2000 * Math.pow(2, reconnectAttempts),
              10000
            );
            console.log(
              `[OVERLAY] Reconnecting in ${delay}ms... (attempt ${
                reconnectAttempts + 1
              }/${maxReconnectAttempts})`
            );
            reconnectAttempts++;

            reconnectTimeoutRef.current = setTimeout(() => {
              connect();
            }, delay);
          } else {
            console.warn(
              "[OVERLAY] Max reconnect attempts reached. Please start main.py to connect."
            );
          }
        };
      } catch (error) {
        console.error("[OVERLAY] Failed to create WebSocket:", error);
        setIsConnected(false);

        // Retry connection
        if (reconnectAttempts < maxReconnectAttempts) {
          const delay = 3000;
          reconnectAttempts++;
          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, delay);
        }
      }
    };

    // Initial connection
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (websocket) {
        websocket.close();
      }
    };
  }, []);

  const sendCommand = useCallback(
    (command: string) => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(
          JSON.stringify({
            type: "command",
            command: command,
          })
        );
        setState((prev) => ({
          ...prev,
          isInputOpen: false,
          state: "processing",
        }));
      } else {
        console.error("[OVERLAY] WebSocket not connected");
      }
    },
    [ws]
  );

  const toggleInput = useCallback(() => {
    setState((prev) => ({
      ...prev,
      isInputOpen: !prev.isInputOpen,
    }));

    // Make window clickable when input is open
    if (window.electronAPI) {
      window.electronAPI.setClickable(!state.isInputOpen);
    }
  }, [state.isInputOpen]);

  return {
    state,
    sendCommand,
    toggleInput,
    isConnected,
  };
}

// Extend Window interface for Electron API
declare global {
  interface Window {
    electronAPI?: {
      setClickable: (clickable: boolean) => void;
      setIgnoreMouseEvents: (
        ignore: boolean,
        options?: { forward?: boolean }
      ) => void;
      getAssistantState: () => Promise<AssistantState>;
      sendCommand: (command: string) => void;
      onStateUpdate: (callback: (state: AssistantState) => void) => void;
      onVoiceRecognized: (callback: (text: string) => void) => void;
      onSpeaking: (callback: (text: string) => void) => void;
    };
  }
}
