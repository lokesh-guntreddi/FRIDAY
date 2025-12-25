import speech_recognition as sr
import time
import logging

# Global microphone instance to avoid reinitialization issues
_microphone = None
_recognizer = None
_last_tts_time = 0  # Track when TTS last finished

def _get_recognizer():
    """Get or create recognizer instance"""
    global _recognizer
    if _recognizer is None:
        _recognizer = sr.Recognizer()
        _recognizer.energy_threshold = 300
        _recognizer.dynamic_energy_threshold = True
        _recognizer.pause_threshold = 0.8
    return _recognizer

def _get_microphone():
    """Get or create microphone instance"""
    global _microphone
    try:
        if _microphone is None:
            _microphone = sr.Microphone()
        return _microphone
    except Exception as e:
        logging.error(f"[VOICE] Failed to get microphone: {e}")
        # Try to recreate
        _microphone = None
        try:
            _microphone = sr.Microphone()
            return _microphone
        except Exception as e2:
            logging.error(f"[VOICE] Failed to recreate microphone: {e2}")
            raise

def wait_after_tts():
    """Wait after TTS to let echo settle"""
    global _last_tts_time
    current_time = time.time()
    time_since_tts = current_time - _last_tts_time
    
    # If TTS finished recently, wait longer to avoid echo
    if time_since_tts < 3.0:
        wait_time = 3.0 - time_since_tts
        logging.debug(f"[VOICE] Waiting {wait_time:.2f}s after TTS to avoid echo")
        time.sleep(wait_time)
    elif time_since_tts < 5.0:
        # Still wait a bit if TTS was recent
        wait_time = 0.5
        logging.debug(f"[VOICE] Brief wait after recent TTS")
        time.sleep(wait_time)

def notify_tts_finished():
    """Call this when TTS finishes speaking"""
    global _last_tts_time
    _last_tts_time = time.time()

def listen_command():
    """Listen for voice command with improved echo handling"""
    print("[VOICE] DEBUG: Entering listen_command()")
    
    # Wait after TTS if needed
    wait_after_tts()
    
    recognizer = _get_recognizer()
    microphone = _get_microphone()
    
    try:
        # Use context manager for proper cleanup
        with microphone as source:
            # Optimize ambient noise adjustment - only do full calibration every 5 attempts
            # to reduce delay and prevent rapid state changes
            if not hasattr(recognizer, '_calibration_count'):
                recognizer._calibration_count = 0
            recognizer._calibration_count += 1
            
            # Full calibration every 5 attempts, quick calibration otherwise
            if recognizer._calibration_count % 5 == 1 or recognizer._calibration_count <= 3:
                print("[VOICE] Adjusting for ambient noise...")
                recognizer.adjust_for_ambient_noise(source, duration=0.6)
            else:
                # Quick calibration for faster response
                recognizer.adjust_for_ambient_noise(source, duration=0.3)
            
            # Increase energy threshold slightly after TTS to avoid echo
            time_since_tts = time.time() - _last_tts_time
            if time_since_tts < 5.0:
                original_threshold = recognizer.energy_threshold
                recognizer.energy_threshold = max(400, original_threshold + 100)
                logging.debug(f"[VOICE] Increased energy threshold to {recognizer.energy_threshold} (post-TTS)")
            
            print("[VOICE] Listening...")
            
            try:
                # Listen with timeout
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=None)
                print("[VOICE] DEBUG: Audio captured successfully")
                
            except sr.WaitTimeoutError:
                print("[VOICE] DEBUG: No speech detected (timeout), listening again...")
                # Reset energy threshold
                if time_since_tts < 5.0:
                    recognizer.energy_threshold = 300
                return None

            # Reset energy threshold after capture
            if time_since_tts < 5.0:
                recognizer.energy_threshold = 300

            try:
                text = recognizer.recognize_google(audio).lower().strip()
                print("[VOICE] Heard:", text)
                logging.info(f"[VOICE] Heard: {text}")

                if text.startswith("friday"):
                    command = text[6:].strip()  # Safe removal of "friday"
                    if command:
                        print("[VOICE] Command:", command)
                        logging.info(f"[VOICE] Command: {command}")
                        
                        # Notify React overlay of recognized voice
                        try:
                            from react_overlay_bridge import notify_voice_recognized
                            notify_voice_recognized(command)
                        except Exception as e:
                            logging.debug(f"[VOICE] Could not notify overlay: {e}")
                        
                        return command
                    else:
                        print("[VOICE] DEBUG: Only 'friday' heard, no command")
                        logging.debug("[VOICE] DEBUG: Only 'friday' heard, no command")
                return None

            except sr.UnknownValueError:
                # Don't log every failure to reduce noise (only log occasionally)
                if not hasattr(recognizer, '_failure_count'):
                    recognizer._failure_count = 0
                recognizer._failure_count += 1
                if recognizer._failure_count % 10 == 0:
                    logging.debug(f"[VOICE] Could not understand audio (failure #{recognizer._failure_count})")
                # Don't print every failure to reduce console noise
                return None
            except sr.RequestError as e:
                print(f"[VOICE] Google API error: {e}")
                logging.error(f"[VOICE] Google API error: {e}")
                return None
                
    except Exception as e:
        logging.error(f"[VOICE] Unexpected error in listen_command: {e}")
        print(f"[VOICE] Error: {e}")
        # Reset microphone on error to force reinitialization
        global _microphone, _recognizer
        _microphone = None
        # Don't reset recognizer, just microphone
        # Wait a bit before retrying
        time.sleep(1.0)
        return None