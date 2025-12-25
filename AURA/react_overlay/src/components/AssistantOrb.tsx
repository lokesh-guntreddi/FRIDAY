import React, { useState, useEffect, useRef, useMemo } from "react";
import {
  motion,
  useMotionValue,
  useSpring,
  AnimatePresence,
} from "framer-motion";
import { useAssistantBridge } from "../hooks/useAssistantBridge";
import type { VoiceState } from "../types/VoiceState";
import "./AssistantOrb.css";

// ============= PREMIUM AI VOICE ASSISTANT DESIGN =============
// ChatGPT Voice / Siri / Gemini level quality

const RING_SIZE = 120; // Energy ring size
const WAVE_WIDTH = 200; // Audio light wave width

// Motion timing - elastic, organic
const TIMING = {
  IDLE_DEFORM: 8, // Very slow organic deformation
  LISTENING_DEFORM: 4, // Subtle deformation when listening
  SPEAKING_DEFORM: 2, // Elastic deformation when speaking
  WAVE_FLOW: 3, // Light wave flow duration
  STATE_TRANSITION: 0.6,
  TEXT_APPEAR: 0.4,
  TEXT_DISSOLVE: 0.5,
} as const;

// ============= COMPONENT =============

interface ChatMessage {
  id: string;
  text: string;
  type: "command" | "response";
  timestamp: number;
}

export function AssistantOrb() {
  const { state, sendCommand, toggleInput, isConnected } = useAssistantBridge();
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [showChatHistory, setShowChatHistory] = useState(false);
  const [currentResponse, setCurrentResponse] = useState(""); // Current speaking text
  const [lastResponseId, setLastResponseId] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const positionRef = useRef({ x: 0, y: 0 });

  // Track response text to match with speech (fix duplicate issue)
  const responseIdRef = useRef<string | null>(null);

  useEffect(() => {
    if (state.speakingText) {
      const newText = state.speakingText;
      // Always update currentResponse when speakingText changes
      // Use functional update to ensure we get the latest value
      setCurrentResponse((prev) => {
        // Check if this is a new response
        if (newText !== prev) {
          // New response - generate new ID
          const newId = `resp-${Date.now()}`;
          responseIdRef.current = newId;
          setLastResponseId(newId);
        }
        return newText;
      });
    } else if (state.state === "idle" && currentResponse) {
      // State is idle and we have a response - add to chat history
      const currentId = responseIdRef.current || lastResponseId;
      if (currentResponse && currentId) {
        setChatHistory((prev) => {
          // Avoid duplicates - check if last message is the same
          const lastMsg = prev[prev.length - 1];
          if (
            lastMsg &&
            lastMsg.text === currentResponse &&
            lastMsg.type === "response"
          ) {
            return prev;
          }
          return [
            ...prev,
            {
              id: currentId,
              text: currentResponse,
              type: "response",
              timestamp: Date.now(),
            },
          ];
        });
      }
      // Clear after delay
      const timer = setTimeout(() => {
        setCurrentResponse("");
        setLastResponseId(null);
        responseIdRef.current = null;
      }, 1000);
      return () => clearTimeout(timer);
    }
  }, [state.speakingText, state.state, currentResponse, lastResponseId]);

  // Track recognized voice commands - add to chat history
  useEffect(() => {
    if (state.recognizedText) {
      const cmdId = `cmd-${Date.now()}`;
      setChatHistory((prev) => {
        // Avoid duplicates
        const lastMsg = prev[prev.length - 1];
        if (
          lastMsg &&
          lastMsg.text === state.recognizedText &&
          lastMsg.type === "command"
        ) {
          return prev;
        }
        return [
          ...prev,
          {
            id: cmdId,
            text: state.recognizedText!,
            type: "command",
            timestamp: Date.now(),
          },
        ];
      });
    }
  }, [state.recognizedText]);

  // Context-aware positioning
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      positionRef.current = { x: e.clientX, y: e.clientY };
    };
    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, []);

  const getInitialPosition = () => {
    const pos = positionRef.current;
    const screenWidth = window.innerWidth || 1920;
    const screenHeight = window.innerHeight || 1080;

    const baseX =
      pos.x > 0 && pos.x < screenWidth
        ? pos.x - RING_SIZE / 2
        : screenWidth - RING_SIZE - 40;
    const baseY =
      pos.y > 0 && pos.y < screenHeight
        ? pos.y + 80
        : screenHeight - RING_SIZE - 40;

    return {
      x: Math.max(20, Math.min(screenWidth - RING_SIZE - 20, baseX)),
      y: Math.max(20, Math.min(screenHeight - RING_SIZE - 20, baseY)),
    };
  };

  const [initialPos, setInitialPos] = useState(() => {
    if (typeof window !== "undefined") {
      return getInitialPosition();
    }
    return { x: 1800, y: 1000 };
  });

  useEffect(() => {
    if (typeof window === "undefined") return;
    const updatePosition = () => setInitialPos(getInitialPosition());
    const timer = setTimeout(updatePosition, 100);
    window.addEventListener("resize", updatePosition);
    return () => {
      clearTimeout(timer);
      window.removeEventListener("resize", updatePosition);
    };
  }, []);

  const x = useMotionValue(initialPos.x);
  const y = useMotionValue(initialPos.y);

  useEffect(() => {
    x.set(initialPos.x);
    y.set(initialPos.y);
  }, [initialPos.x, initialPos.y, x, y]);

  const springConfig = { stiffness: 200, damping: 30 };
  const xSpring = useSpring(x, springConfig);
  const ySpring = useSpring(y, springConfig);

  // Video-based assistant UI with seamless looping and state-based colors
  const VideoAssistant = ({ voiceState }: { voiceState: VoiceState }) => {
    const videoRef = useRef<HTMLVideoElement>(null);
    // State checks for playback rate
    const isSpeaking = voiceState === "speaking";
    const isProcessing = voiceState === "processing";
    const isListening = voiceState === "listening";

    // Debug: Log state changes
    useEffect(() => {
      console.log(`[VideoAssistant] State changed to: ${voiceState}`);
    }, [voiceState]);

    useEffect(() => {
      const video = videoRef.current;
      if (!video) return;

      // Better seamless loop - use seeking event to prevent glitch
      const handleSeeking = () => {
        // If video seeks to end, loop back to start
        if (video.duration && video.currentTime >= video.duration - 0.05) {
          video.currentTime = 0.01; // Small offset to prevent exact loop point
        }
      };

      const handleTimeUpdate = () => {
        // Loop seamlessly when very close to end
        if (video.duration && video.currentTime >= video.duration - 0.05) {
          video.currentTime = 0.01;
        }
      };

      // Ensure video plays continuously
      const playVideo = async () => {
        try {
          if (video.paused) {
            await video.play();
          }
        } catch (e) {
          // Ignore play errors
        }
      };

      video.addEventListener("seeking", handleSeeking);
      video.addEventListener("timeupdate", handleTimeUpdate);
      video.addEventListener("loadedmetadata", playVideo);
      video.addEventListener("canplay", playVideo);

      // Set loop attribute for native looping
      video.loop = true;
      playVideo();

      return () => {
        video.removeEventListener("seeking", handleSeeking);
        video.removeEventListener("timeupdate", handleTimeUpdate);
        video.removeEventListener("loadedmetadata", playVideo);
        video.removeEventListener("canplay", playVideo);
      };
    }, []);

    // Adjust playback based on state
    useEffect(() => {
      const video = videoRef.current;
      if (!video) return;

      if (isSpeaking) {
        video.playbackRate = 1.2;
      } else if (isListening) {
        video.playbackRate = 1.0;
      } else if (isProcessing) {
        video.playbackRate = 0.8;
      } else {
        video.playbackRate = 0.6;
      }
    }, [isSpeaking, isListening, isProcessing]);

    // Get color filter based on state - use useMemo to ensure reactivity
    // Color mapping: listening=WHITE, processing=RED, speaking=BLUE, idle=GREEN
    const colorFilter = useMemo(() => {
      switch (voiceState) {
        case "listening":
          // WHITE for listening - remove all color, pure white
          return "grayscale(100%) saturate(0) brightness(2.2) contrast(1.0)";
        case "processing":
          // RED for processing - rotate to get red from purple base
          // Purple is ~270deg, red is 0deg, so rotate -270deg or +90deg
          // But let's try -90deg which should give us a red-orange-red color
          return "hue-rotate(-90deg) saturate(2.3) contrast(1.9) brightness(1.6)";
        case "speaking":
          // BLUE for speaking - keep as is (this works)
          return "hue-rotate(200deg) saturate(1.6) contrast(1.4) brightness(1.3)";
        case "idle":
        default:
          // GREEN for idle - keep as is (this works)
          return "hue-rotate(140deg) saturate(1.5) contrast(1.3) brightness(1.2)";
      }
    }, [voiceState]);

    // Get glow color based on state - use useMemo to ensure reactivity
    const glowColor = useMemo(() => {
      switch (voiceState) {
        case "listening":
          return "rgba(255, 255, 255, 1.0)"; // WHITE glow - maximum brightness
        case "processing":
          return "rgba(220, 38, 38, 0.95)"; // RED glow - better red color, very bright
        case "speaking":
          return "rgba(59, 130, 246, 0.8)"; // BLUE glow - brighter
        case "idle":
        default:
          return "rgba(34, 197, 94, 0.7)"; // GREEN glow - brighter
      }
    }, [voiceState]);

    // Debug logging when state changes
    useEffect(() => {
      const stateColor =
        voiceState === "listening"
          ? "WHITE"
          : voiceState === "processing"
          ? "RED"
          : voiceState === "speaking"
          ? "BLUE"
          : "GREEN";
      console.log(
        `[VideoAssistant] State: ${voiceState} (${stateColor}) | Filter: ${colorFilter.substring(
          0,
          40
        )}...`
      );
    }, [voiceState, colorFilter, glowColor]);

    return (
      <div className="video-assistant-container">
        <video
          ref={videoRef}
          src="/assistant.mp4"
          className="assistant-video"
          loop
          playsInline
          muted
          autoPlay
          style={{
            width: RING_SIZE,
            height: RING_SIZE,
            objectFit: "cover",
            filter: `${colorFilter} drop-shadow(0 0 30px ${glowColor})`,
            opacity: 1,
            mixBlendMode: "screen",
            transition:
              "filter 0.6s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.4s ease",
          }}
        />
      </div>
    );
  };

  // Audio-reactive light waves (horizontal flowing ribbons)
  const AudioLightWaves = ({ isSpeaking }: { isSpeaking: boolean }) => {
    if (!isSpeaking) return null;

    const waves = Array.from({ length: 5 }, (_, i) => i);

    return (
      <div className="audio-waves-container">
        {waves.map((i) => (
          <motion.div
            key={i}
            className="audio-wave"
            style={{
              background: `linear-gradient(90deg, 
                transparent 0%, 
                rgba(${168 - i * 10}, ${85 + i * 5}, ${247 - i * 8}, ${
                0.4 - i * 0.05
              }) 20%,
                rgba(${99 + i * 5}, ${102 + i * 3}, ${241 - i * 5}, ${
                0.5 - i * 0.05
              }) 50%,
                rgba(${59 + i * 3}, ${130 - i * 5}, ${246 - i * 8}, ${
                0.4 - i * 0.05
              }) 80%,
                transparent 100%)`,
              height: `${8 + i * 2}px`,
              width: `${WAVE_WIDTH}px`,
              position: "absolute",
              top: `${-30 + i * 8}px`,
              left: "50%",
              transform: "translateX(-50%)",
              borderRadius: "4px",
              opacity: 0.6 - i * 0.1,
            }}
            animate={{
              x: [-WAVE_WIDTH, WAVE_WIDTH],
              opacity: [0.3 - i * 0.05, 0.6 - i * 0.1, 0.3 - i * 0.05],
            }}
            transition={{
              duration: TIMING.WAVE_FLOW + i * 0.3,
              repeat: Infinity,
              delay: i * 0.2,
              ease: "linear",
            }}
          />
        ))}
      </div>
    );
  };

  // Processing text with animated ellipsis
  const ProcessingText = ({ voiceState }: { voiceState: VoiceState }) => {
    if (voiceState !== "processing") return null;

    const texts = ["Thinking", "Processing", "Analyzing"];
    const [currentText, setCurrentText] = useState(0);
    const [ellipsis, setEllipsis] = useState("");

    useEffect(() => {
      const textInterval = setInterval(() => {
        setCurrentText((prev) => (prev + 1) % texts.length);
      }, 2500);

      const ellipsisInterval = setInterval(() => {
        setEllipsis((prev) => {
          if (prev === "") return ".";
          if (prev === ".") return "..";
          if (prev === "..") return "...";
          return "";
        });
      }, 500);

      return () => {
        clearInterval(textInterval);
        clearInterval(ellipsisInterval);
      };
    }, []);

    return (
      <motion.div
        className="processing-text"
        key={currentText}
        initial={{ opacity: 0, y: 4 }}
        animate={{ opacity: [0.7, 1, 0.7], y: 0 }}
        transition={{ duration: 0.3, repeat: Infinity }}
      >
        {texts[currentText]}
        {ellipsis}
      </motion.div>
    );
  };

  // Batch text display synchronized with speech (using punctuation as natural breaks)
  // Only show recognized voice commands, not responses
  const FloatingText = () => {
    const [currentBatch, setCurrentBatch] = useState<string>("");
    const [batchIndex, setBatchIndex] = useState(0);
    // Only show recognized voice commands, not responses
    const textToShow = state.recognizedText || null;
    const batchesRef = useRef<string[]>([]);
    const timeoutRef = useRef<NodeJS.Timeout | null>(null);
    const progressionTimeoutRef = useRef<NodeJS.Timeout | null>(null);
    const lastTextRef = useRef<string>("");
    const batchIndexRef = useRef(0);

    // Create batches from text
    useEffect(() => {
      // Only process if text changed
      if (!textToShow) {
        batchesRef.current = [];
        setCurrentBatch("");
        setBatchIndex(0);
        batchIndexRef.current = 0;
        lastTextRef.current = "";
        if (timeoutRef.current) {
          clearTimeout(timeoutRef.current);
          timeoutRef.current = null;
        }
        if (progressionTimeoutRef.current) {
          clearTimeout(progressionTimeoutRef.current);
          progressionTimeoutRef.current = null;
        }
        return;
      }

      if (textToShow === lastTextRef.current) {
        return; // Same text, don't reprocess batches
      }

      // Clear any existing timeouts first
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
        timeoutRef.current = null;
      }
      if (progressionTimeoutRef.current) {
        clearTimeout(progressionTimeoutRef.current);
        progressionTimeoutRef.current = null;
      }

      lastTextRef.current = textToShow;

      // Simplified batching: split by commas, periods, and word count
      const parts: string[] = [];

      // First try splitting by commas and periods (more natural breaks)
      const commaSplit = textToShow.split(/(,\s*)/);
      let tempParts: string[] = [];

      commaSplit.forEach((part, idx) => {
        if (idx % 2 === 0 && part.trim()) {
          // Even index = text part
          tempParts.push(part.trim());
        } else if (idx % 2 === 1 && tempParts.length > 0) {
          // Odd index = comma, attach to last part
          tempParts[tempParts.length - 1] += part;
        }
      });

      // If no commas, split by periods
      if (
        tempParts.length === 0 ||
        (tempParts.length === 1 && !textToShow.includes(","))
      ) {
        const periodSplit = textToShow.split(/([.!?]+\s*)/);
        tempParts = [];
        periodSplit.forEach((part) => {
          if (part.trim()) {
            tempParts.push(part.trim());
          }
        });
      }

      // Process each part and split long ones by word count
      tempParts.forEach((part) => {
        const trimmed = part.trim();
        if (!trimmed) return; // Skip empty parts

        const words = trimmed.split(/\s+/).filter((w) => w.length > 0);
        if (words.length <= 5) {
          // Short enough (5 words or less), use as is
          parts.push(trimmed);
        } else {
          // Too long, split into chunks of 4-5 words
          for (let i = 0; i < words.length; i += 5) {
            const chunk = words.slice(i, i + 5).join(" ");
            if (chunk.trim()) {
              parts.push(chunk.trim());
            }
          }
        }
      });

      // Fallback: if still no parts, use full text or split by word count
      if (parts.length === 0) {
        const words = textToShow.split(/\s+/).filter((w) => w.length > 0);
        // For short text (5 words or less), show as one batch
        if (words.length <= 5) {
          parts.push(textToShow.trim());
        } else {
          // Split longer text into chunks of 5 words
          for (let i = 0; i < words.length; i += 5) {
            const batch = words.slice(i, i + 5).join(" ");
            if (batch.trim()) {
              parts.push(batch.trim());
            }
          }
        }
      }

      // Filter out empty parts
      batchesRef.current = parts.filter((p) => p && p.trim().length > 0);

      // Ensure we have at least one batch
      if (batchesRef.current.length === 0) {
        batchesRef.current = [textToShow.trim()];
      }

      // Reset to first batch and display it immediately
      if (batchesRef.current.length > 0) {
        const firstBatch = batchesRef.current[0];
        batchIndexRef.current = 0;
        setBatchIndex(0);
        setCurrentBatch(firstBatch); // Set batch immediately
        console.log(
          `[FloatingText] Displaying batch 1/${
            batchesRef.current.length
          }: "${firstBatch.substring(0, 40)}..."`
        );

        // Schedule next batch if there are multiple
        if (batchesRef.current.length > 1) {
          console.log(
            `[FloatingText] Created ${batchesRef.current.length} batches, will start progression in 1.5s`
          );

          // Start batch progression after a short delay
          const scheduleNext = () => {
            // Get current index from ref (most up-to-date)
            const currentIdx = batchIndexRef.current;

            if (currentIdx >= batchesRef.current.length - 1) {
              console.log(
                `[FloatingText] Last batch (${
                  currentIdx + 1
                }) reached, stopping progression`
              );
              progressionTimeoutRef.current = null;
              return; // Last batch, stop progression
            }

            const currentBatchText = batchesRef.current[currentIdx] || "";
            const wordCount = currentBatchText.split(/\s+/).length;
            // ~0.5s per word, minimum 1.5s, maximum 3s
            const displayTime = Math.min(Math.max(wordCount * 500, 1500), 3000);

            console.log(
              `[FloatingText] Batch ${
                currentIdx + 1
              } showing for ${displayTime}ms, then moving to batch ${
                currentIdx + 2
              }`
            );

            progressionTimeoutRef.current = setTimeout(() => {
              const nextIdx = currentIdx + 1;

              if (nextIdx < batchesRef.current.length) {
                const nextBatch = batchesRef.current[nextIdx];
                console.log(
                  `[FloatingText] Moving to batch ${nextIdx + 1}/${
                    batchesRef.current.length
                  }: "${nextBatch.substring(0, 40)}..."`
                );

                // Update ref first (for immediate access)
                batchIndexRef.current = nextIdx;

                // Update state - React will batch these
                setBatchIndex(nextIdx);
                setCurrentBatch(nextBatch);

                // Clear timeout ref
                progressionTimeoutRef.current = null;

                // Schedule next batch immediately (state updates are async but will be processed)
                scheduleNext();
              } else {
                console.log(
                  `[FloatingText] All batches shown, progression complete`
                );
                progressionTimeoutRef.current = null;
              }
            }, displayTime);
          };

          // Start progression after initial display
          timeoutRef.current = setTimeout(() => {
            console.log(`[FloatingText] Starting batch progression`);
            scheduleNext();
          }, 1500); // Show first batch for 1.5 seconds before progressing
        } else {
          console.log(
            `[FloatingText] Single batch only, no progression needed`
          );
        }
      }

      return () => {
        if (timeoutRef.current) {
          clearTimeout(timeoutRef.current);
          timeoutRef.current = null;
        }
        if (progressionTimeoutRef.current) {
          clearTimeout(progressionTimeoutRef.current);
          progressionTimeoutRef.current = null;
        }
      };
    }, [textToShow]);

    // Show text if we have text to show
    if (!textToShow) {
      return null;
    }

    // If no batch is set yet, use the full text
    const displayText = currentBatch || textToShow;

    // Ensure we have text to display
    if (!displayText || displayText.trim().length === 0) {
      return null;
    }

    // Create a unique key based on batch index and batch content
    const batchKey = `batch-${batchIndex}-${displayText
      .substring(0, 30)
      .replace(/\s/g, "-")}-${Date.now()}`;

    return (
      <AnimatePresence mode="wait" initial={false}>
        <motion.div
          key={batchKey}
          className="floating-text"
          initial={{ opacity: 0, y: 10, filter: "blur(4px)" }}
          animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
          exit={{ opacity: 0, y: -20, filter: "blur(4px)" }}
          transition={{
            duration: 0.4,
            ease: "easeInOut",
          }}
          style={{
            display: "block",
            visibility: "visible",
          }}
        >
          {displayText}
        </motion.div>
      </AnimatePresence>
    );
  };

  // Chat history panel
  const ChatHistoryPanel = () => {
    if (!showChatHistory) return null;

    return (
      <motion.div
        className="chat-history-panel"
        initial={{ opacity: 0, scale: 0.95, y: 10 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.95, y: 10 }}
        transition={{ duration: 0.3 }}
      >
        <div className="chat-history-header">
          <h3>Chat History</h3>
          <button
            className="close-chat-button"
            onClick={() => setShowChatHistory(false)}
          >
            ×
          </button>
        </div>
        <div className="chat-history-content">
          {chatHistory.length === 0 ? (
            <div className="empty-chat">No messages yet</div>
          ) : (
            chatHistory.map((msg) => (
              <div key={msg.id} className={`chat-message ${msg.type}`}>
                <div className="chat-message-text">{msg.text}</div>
              </div>
            ))
          )}
        </div>
      </motion.div>
    );
  };

  // Input field with chat button (fixed glitch - prevent re-renders)
  const InputField = () => {
    const [localInputValue, setLocalInputValue] = useState("");
    const isInputOpenRef = useRef(false);

    useEffect(() => {
      isInputOpenRef.current = state.isInputOpen;
      if (state.isInputOpen) {
        const timer = setTimeout(() => {
          inputRef.current?.focus();
        }, 150);
        return () => clearTimeout(timer);
      } else {
        // Clear input when closed
        setLocalInputValue("");
      }
    }, [state.isInputOpen]);

    const handleSubmit = (e: React.FormEvent) => {
      e.preventDefault();
      if (localInputValue.trim()) {
        sendCommand(localInputValue.trim());
        setLocalInputValue("");
        toggleInput();
      }
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
      if (e.key === "Escape") {
        toggleInput();
      }
    };

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      // Prevent glitch by updating local state only
      setLocalInputValue(e.target.value);
    };

    if (!state.isInputOpen) return null;

    return (
      <motion.div
        className="input-container"
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.9 }}
        transition={{ duration: 0.2 }}
        layoutId="input-container"
      >
        <button
          className="chat-history-button"
          onClick={(e) => {
            e.stopPropagation();
            setShowChatHistory(!showChatHistory);
          }}
          title="Chat History"
        >
          💬
        </button>
        <form onSubmit={handleSubmit} className="input-form">
          <input
            ref={inputRef}
            type="text"
            value={localInputValue}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            placeholder="Type a command..."
            className="input-field"
            autoComplete="off"
          />
          <button type="submit" className="send-button">
            →
          </button>
        </form>
      </motion.div>
    );
  };

  // Click-through handling
  useEffect(() => {
    let hoverTimeout: NodeJS.Timeout;
    let isNearBox = false;

    const checkMousePosition = (e: MouseEvent) => {
      const container = document.querySelector(".assistant-container");
      if (!container) return;

      const rect = container.getBoundingClientRect();
      const padding = 30;
      const isNear =
        e.clientX >= rect.left - padding &&
        e.clientX <= rect.right + padding &&
        e.clientY >= rect.top - padding &&
        e.clientY <= rect.bottom + padding;

      if (isNear && !isNearBox) {
        isNearBox = true;
        if (window.electronAPI) {
          window.electronAPI.setIgnoreMouseEvents(false);
        }
      } else if (!isNear && isNearBox) {
        isNearBox = false;
        if (!state.isInputOpen && !showChatHistory) {
          hoverTimeout = setTimeout(() => {
            if (window.electronAPI && !state.isInputOpen && !showChatHistory) {
              window.electronAPI.setIgnoreMouseEvents(true, { forward: true });
            }
          }, 300);
        }
      }
    };

    window.addEventListener("mousemove", checkMousePosition);
    return () => {
      window.removeEventListener("mousemove", checkMousePosition);
      clearTimeout(hoverTimeout);
    };
  }, [state.isInputOpen, showChatHistory]);

  useEffect(() => {
    if (state.isInputOpen || showChatHistory) {
      if (window.electronAPI) {
        window.electronAPI.setIgnoreMouseEvents(false);
      }
    } else {
      const timer = setTimeout(() => {
        if (window.electronAPI && !state.isInputOpen && !showChatHistory) {
          window.electronAPI.setIgnoreMouseEvents(true, { forward: true });
        }
      }, 100);
      return () => clearTimeout(timer);
    }
  }, [state.isInputOpen, showChatHistory]);

  return (
    <>
      {!isConnected && (
        <motion.div
          className="connection-status"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          Not Connected
        </motion.div>
      )}

      <motion.div
        className="assistant-container"
        style={{
          position: "fixed",
          x: xSpring,
          y: ySpring,
          zIndex: 9999,
          pointerEvents: "auto",
        }}
        drag
        dragMomentum={false}
        dragElastic={0.05}
        dragConstraints={{
          left: 20,
          right: window.innerWidth - RING_SIZE - 20,
          top: 20,
          bottom: window.innerHeight - RING_SIZE - 20,
        }}
      >
        <div
          className="assistant-trigger"
          onClick={toggleInput}
          style={{
            width: RING_SIZE,
            height: RING_SIZE,
            cursor: "pointer",
            position: "relative",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <VideoAssistant voiceState={state.state || "idle"} />
          <AudioLightWaves isSpeaking={state.state === "speaking"} />
          <ProcessingText voiceState={state.state || "idle"} />
        </div>

        {/* FloatingText positioned relative to assistant-trigger */}
        <FloatingText />
        <InputField />
        <AnimatePresence>
          {showChatHistory && <ChatHistoryPanel />}
        </AnimatePresence>
      </motion.div>
    </>
  );
}
