import logging
import threading
import time
import os
from voice import listen_command
from speaker import speak
# Python GUI disabled - using React overlay (Electron) instead
MODERN_GUI = False

# Stub functions for compatibility (GUI calls these but they do nothing)
def set_assistant(inst):
    pass

def set_status(state):
    pass

def update_history(text):
    pass

def start_ui():
    pass

from logic import process_command

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,  # Changed to DEBUG to show all messages
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()  # Ensure output goes to console/terminal
    ]
)

class Assistant:
    """Main assistant class that coordinates all features"""
    
    def __init__(self):
        self.running = True
        
    def process_command(self, command: str):
        """Process a command (from GUI or voice)"""
        if not command or not command.strip():
            return
        
        # Update UI state to processing (React overlay handles this via bridge)
        try:
            # Use logic.py to route command (handles mode switching)
            response = process_command(command)
            
            # Log response for debugging
            logging.info(f"[MAIN] Response received: {response}")
            print(f"[MAIN] Response received: {response}")
            
            # Update history (React overlay handles this via bridge)
            # Python GUI is disabled
            
            # Speak the response (queue handles sequencing automatically)
            if response:
                logging.info("[ACTION] Speaking response...")
                print("[ACTION] Speaking response...")
                speak(response)
                logging.info("[ACTION] Response spoken")
        except Exception as e:
            logging.error(f"Command processing error: {e}")
            error_msg = "Something went wrong."
            # React overlay handles UI updates via bridge
            speak(error_msg)
        # Note: idle state is set by speaker.py after TTS finishes
        # No need to set it here as it would conflict
    
    def voice_loop(self):
        """Voice command loop (runs in background thread)"""
        speak("Friday is ready.")
        # Wait after initial greeting to avoid echo
        time.sleep(2.0)
        
        consecutive_failures = 0
        last_state = None
        
        while self.running:
            try:
                # Notify React overlay only if state changed (debouncing)
                try:
                    from react_overlay_bridge import notify_listening, notify_idle
                    if last_state != "listening":
                        notify_listening()
                        last_state = "listening"
                except Exception as e:
                    logging.debug(f"[MAIN] Could not notify overlay: {e}")
                
                command = listen_command()
                
                if not command:
                    # No command heard - add delay to prevent rapid cycling
                    consecutive_failures += 1
                    
                    # Exponential backoff for consecutive failures (max 2 seconds)
                    backoff_delay = min(0.5 + (consecutive_failures * 0.1), 2.0)
                    
                    # Only notify idle if we were in listening state (prevent rapid state changes)
                    try:
                        if last_state != "idle":
                            notify_idle()
                            last_state = "idle"
                    except:
                        pass
                    
                    # Wait before next attempt to prevent UI glitching
                    time.sleep(backoff_delay)
                    continue
                
                # Command heard successfully - reset failure counter
                consecutive_failures = 0
                
                # Command heard, update to processing
                try:
                    from react_overlay_bridge import notify_processing
                    if last_state != "processing":
                        notify_processing()
                        last_state = "processing"
                except:
                    pass
                
                speak("Working on it.")
                # Small delay to let TTS finish before processing
                time.sleep(0.5)
                self.process_command(command)
                
                # Wait after processing before listening again to avoid echo
                time.sleep(1.5)
                
                # After processing completes, go back to listening state
                try:
                    from react_overlay_bridge import notify_listening
                    notify_listening()
                    last_state = "listening"
                except:
                    pass
                
                # Reset state tracking after processing
                # Don't reset last_state here, keep it as "listening"
            except Exception as e:
                logging.error(f"Voice loop error: {e}")
                error_msg = "Something went wrong."
                consecutive_failures += 1
                try:
                    from react_overlay_bridge import notify_idle
                    if last_state != "idle":
                        notify_idle()
                        last_state = "idle"
                except:
                    pass
                speak(error_msg)
                # Wait after error message
                time.sleep(2.0)

def kill_port_process(port):
    """Kill process using a specific port (Windows)"""
    try:
        import subprocess
        import sys
        
        if sys.platform == 'win32':
            # Find process using the port
            result = subprocess.run(
                ['netstat', '-ano'],
                capture_output=True,
                text=True,
                shell=True
            )
            
            # Parse output to find PID
            for line in result.stdout.split('\n'):
                if f':{port}' in line and 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) > 4:
                        pid = parts[-1]
                        try:
                            # Kill the process
                            subprocess.run(['taskkill', '/F', '/PID', pid], 
                                         capture_output=True, shell=True)
                            logging.info(f"[MAIN] Killed process on port {port} (PID: {pid})")
                            time.sleep(1)
                            return True
                        except:
                            pass
        return False
    except Exception as e:
        logging.debug(f"[MAIN] Could not kill port {port}: {e}")
        return False

def launch_electron_overlay():
    """Launch Electron React overlay automatically"""
    try:
        import subprocess
        import sys
        
        # Get the react_overlay directory path
        current_dir = os.path.dirname(os.path.abspath(__file__))
        react_overlay_dir = os.path.join(current_dir, 'react_overlay')
        
        logging.info(f"[MAIN] Checking React overlay directory: {react_overlay_dir}")
        
        if not os.path.exists(react_overlay_dir):
            logging.error(f"[MAIN] React overlay directory not found: {react_overlay_dir}")
            logging.info("[MAIN] Please run: cd react_overlay && npm install && npm run electron:dev")
            return None
        
        # Check if node_modules exists (dependencies installed)
        node_modules = os.path.join(react_overlay_dir, 'node_modules')
        if not os.path.exists(node_modules):
            logging.error("[MAIN] React overlay dependencies not installed")
            logging.info("[MAIN] Installing dependencies...")
            logging.info("[MAIN] Please run: cd react_overlay && npm install")
            return None
        
        # Check if package.json exists
        package_json = os.path.join(react_overlay_dir, 'package.json')
        if not os.path.exists(package_json):
            logging.error(f"[MAIN] package.json not found in {react_overlay_dir}")
            return None
        
        # Check if port 5173 is in use and kill it
        logging.info("[MAIN] Checking if port 5173 is available...")
        kill_port_process(5173)
        time.sleep(1)
        
        logging.info("[MAIN] Launching Electron overlay...")
        
        # Launch Electron in development mode
        if sys.platform == 'win32':
            # Windows - launch without hiding output
            cmd = 'npm run electron:dev'
            logging.info(f"[MAIN] Running command: {cmd}")
            logging.info(f"[MAIN] Working directory: {react_overlay_dir}")
            
            # Launch in a new console window so we can see output
            process = subprocess.Popen(
                cmd,
                cwd=react_overlay_dir,
                shell=True
                # Don't pipe stdout/stderr so output is visible
            )
        else:
            # Linux/Mac
            cmd = ['npm', 'run', 'electron:dev']
            process = subprocess.Popen(
                cmd,
                cwd=react_overlay_dir
            )
        
        # Wait a moment for Electron to start
        time.sleep(5)  # Increased wait time for Vite + Electron to start
        
        # Check if process is still running
        if process.poll() is not None:
            logging.error(f"[MAIN] Electron process exited immediately (code: {process.returncode})")
            logging.error("[MAIN] Check the console window that opened for error messages")
            logging.info("[MAIN] Try running manually: cd react_overlay && npm run electron:dev")
            return None
        
        logging.info(f"[MAIN] ✓ Electron overlay process started (PID: {process.pid})")
        logging.info("[MAIN] ✓ Electron window should appear in a few seconds...")
        logging.info("[MAIN] ✓ Look for a transparent window with a floating orb in the bottom-right")
        return process
        
    except Exception as e:
        logging.error(f"[MAIN] Failed to launch Electron overlay: {e}", exc_info=True)
        logging.info("[MAIN] Please start manually: cd react_overlay && npm run electron:dev")
        return None

def main():
    assistant = Assistant()
    
    # Start React overlay bridge (WebSocket server) - MUST start first
    try:
        from react_overlay_bridge import run_bridge
        bridge_thread = run_bridge()
        logging.info("[MAIN] React overlay bridge started on ws://localhost:8765")
        # Give bridge a moment to start
        time.sleep(1)
    except Exception as e:
        logging.warning(f"[MAIN] React overlay bridge not available: {e}")
        logging.info("[MAIN] Continuing without React overlay...")
    
    # Initialize task automation system
    try:
        from task_automation import get_automation
        from task_examples import setup_common_tasks
        
        automation = get_automation()
        setup_common_tasks()  # Setup common automation tasks
        automation.start()  # Start the automation system
        logging.info("[MAIN] Task automation system started")
    except Exception as e:
        logging.warning(f"[MAIN] Task automation not available: {e}")
    
    # Set assistant (for compatibility, but GUI is disabled)
    set_assistant(assistant)
    
    # Start voice loop in background thread
    voice_thread = threading.Thread(target=assistant.voice_loop, daemon=True)
    voice_thread.start()
    logging.info("[MAIN] Voice loop started")
    
    # Launch Electron overlay automatically
    electron_process = launch_electron_overlay()
    
    if electron_process:
        logging.info("[MAIN] Running with Electron overlay (React UI)")
    else:
        logging.info("[MAIN] Running in background mode")
        logging.info("[MAIN] To start React overlay manually: cd react_overlay && npm run electron:dev")
    
    # Keep running until interrupted
    try:
        while assistant.running:
            time.sleep(1)
            # Check if Electron process is still running
            if electron_process and electron_process.poll() is not None:
                logging.warning("[MAIN] Electron overlay closed, relaunching...")
                time.sleep(2)
                electron_process = launch_electron_overlay()
    except KeyboardInterrupt:
        logging.info("[MAIN] Shutting down...")
        assistant.running = False
        
        # Stop Electron if running
        if electron_process:
            try:
                electron_process.terminate()
                electron_process.wait(timeout=5)
            except:
                try:
                    electron_process.kill()
                except:
                    pass
    
    # Stop task automation when app closes
    try:
        automation = get_automation()
        if automation.running:
            automation.stop()
            logging.info("[MAIN] Task automation system stopped")
    except:
        pass

if __name__ == "__main__":
    main()
