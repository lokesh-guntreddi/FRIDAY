import pyttsx3
import threading
import time
import queue
import logging

# Speech queue to ensure sequential speech (max 10 items to prevent memory issues)
_speech_queue = queue.Queue(maxsize=10)
_speech_thread = None
_speech_thread_lock = threading.Lock()
_running = True

def _speech_worker():
    """Worker thread that processes speech queue sequentially"""
    global _running
    while _running:
        try:
            # Get text from queue (blocks until available)
            text = _speech_queue.get(timeout=1.0)
            
            if text is None:  # Shutdown signal
                break
            
            # Process the speech
            _speak_text(text)
            _speech_queue.task_done()
            
        except queue.Empty:
            continue
        except Exception as e:
            print(f"[SPEAKER ERROR] Worker error: {e}")
            _speech_queue.task_done()

def _speak_text(text):
    """Actually speak the text using TTS"""
    engine = None
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            # Small delay to ensure any previous engine is fully cleaned up
            if attempt > 0:
                time.sleep(0.5)
            
            # Create a fresh engine instance
            engine = pyttsx3.init("sapi5")
            engine.setProperty("rate", 165)
            
            # Record start time for actual speaking duration
            speak_start_time = time.time()
            
            # Speak the text - this blocks until speaking completes
            engine.say(text)
            engine.runAndWait()
            
            # Calculate actual speaking duration
            actual_speak_duration = time.time() - speak_start_time
            logging.info(f"[SPEAKER] Actual speaking duration: {actual_speak_duration:.2f} seconds")
            
            # Notify voice module that TTS finished
            try:
                from voice import notify_tts_finished
                notify_tts_finished()
            except Exception as e:
                import logging
                logging.debug(f"[SPEAKER] Could not notify voice module: {e}")
            
            # Notify React overlay that speaking finished - go idle immediately
            # The frontend already has the estimated duration and will show red for that time
            # The actual duration has passed, so we can go idle now
            try:
                from react_overlay_bridge import notify_idle
                # Small delay to ensure smooth transition
                time.sleep(0.2)
                notify_idle()
                logging.info(f"[SPEAKER] TTS completed ({actual_speak_duration:.2f}s), notified idle")
            except Exception as e:
                import logging
                logging.debug(f"[SPEAKER] Could not notify overlay: {e}")
            
            # Success - break out of retry loop
            break
            
        except RuntimeError as e:
            if "run loop already started" in str(e):
                # Clean up and retry
                if engine:
                    try:
                        engine.stop()
                    except:
                        pass
                    try:
                        if hasattr(engine, 'endLoop'):
                            engine.endLoop()
                    except:
                        pass
                    engine = None
                
                if attempt < max_retries - 1:
                    print(f"[SPEAKER] Retry {attempt + 1}/{max_retries} for: {text[:50]}...")
                    continue
                else:
                    print(f"[SPEAKER ERROR] Failed after {max_retries} attempts: {e}")
            else:
                print(f"[SPEAKER ERROR] Runtime error: {e}")
                break
                
        except Exception as e:
            print(f"[SPEAKER ERROR] Unexpected error: {e}")
            break
        finally:
            # Always clean up engine
            if engine:
                try:
                    engine.stop()
                except:
                    pass
                try:
                    if hasattr(engine, 'endLoop') and hasattr(engine, '_inLoop'):
                        if engine._inLoop:
                            engine.endLoop()
                except:
                    pass
                engine = None

def _start_speech_thread():
    """Start the speech worker thread if not already running"""
    global _speech_thread
    with _speech_thread_lock:
        if _speech_thread is None or not _speech_thread.is_alive():
            _speech_thread = threading.Thread(target=_speech_worker, daemon=True)
            _speech_thread.start()

def speak(text):
    """Speak text using TTS. Uses a queue to ensure sequential speech."""
    if not text or not text.strip():
        return

    text = text.strip()
    print(f"[SPEAKER] {text}")
    
    # Notify React overlay that FRIDAY is speaking
    # Note: We estimate duration here, but actual duration will be measured during TTS
    try:
        from react_overlay_bridge import notify_speaking
        # Estimate duration (roughly 150 words per minute) for initial state update
        word_count = len(text.split())
        estimated_duration = max(2.0, (word_count / 150) * 60)
        notify_speaking(text, estimated_duration)
    except Exception as e:
        logging.debug(f"[SPEAKER] Could not notify overlay: {e}")
    
    # Start worker thread if needed
    _start_speech_thread()
    
    # Add to queue (non-blocking)
    try:
        _speech_queue.put_nowait(text)
    except queue.Full:
        print(f"[SPEAKER ERROR] Queue full, dropping: {text[:50]}...")