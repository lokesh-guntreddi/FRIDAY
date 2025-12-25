"""
Python WebSocket Bridge for React Overlay
Connects Python FRIDAY backend to React overlay UI
"""

import asyncio
import websockets
import json
import logging
import threading
from typing import Dict, Set

# Store connected overlay clients
connected_clients: Set = set()

# Current assistant state
current_state = {
    "state": "idle",  # idle, listening, processing, speaking
    "recognized_text": None,
    "speaking_text": None
}

# Track last sent state to prevent duplicate messages (thread-safe)
_last_sent_state = {
    "state": None,
    "recognized_text": None,
    "speaking_text": None
}
_state_lock = threading.Lock()

# Message queue for broadcasting (thread-safe)
_message_queue = None
_broadcast_task = None
_server_loop = None

# Track last queued message to prevent duplicates in queue
_last_queued_message = None
_queue_lock = threading.Lock()

# Debounce: track last update time to prevent rapid-fire updates
_last_update_time = 0.0
_MIN_UPDATE_INTERVAL = 0.05  # Minimum 50ms between state updates

def _ensure_broadcast_worker(loop):
    """Ensure broadcast worker is running"""
    global _broadcast_task, _message_queue, _server_loop
    _server_loop = loop
    
    if _message_queue is None:
        _message_queue = asyncio.Queue()
    
    if _broadcast_task is None or _broadcast_task.done():
        _broadcast_task = loop.create_task(_broadcast_worker())

async def _broadcast_worker():
    """Worker coroutine that broadcasts messages from queue"""
    while True:
        try:
            message_dict = await _message_queue.get()
            message = json.dumps(message_dict)
            
            disconnected = []
            for client in connected_clients.copy():
                try:
                    await client.send(message)
                except Exception as e:
                    logging.error(f"[BRIDGE] Error sending to client: {e}")
                    disconnected.append(client)
            
            # Remove disconnected clients
            for client in disconnected:
                connected_clients.discard(client)
            
            _message_queue.task_done()
        except Exception as e:
            logging.error(f"[BRIDGE] Broadcast worker error: {e}")

def _broadcast_message(message_dict: Dict):
    """Broadcast message to all connected clients (thread-safe with deduplication)"""
    if not connected_clients:
        return
    
    # Deduplicate at message queue level
    with _queue_lock:
        # Create a hash of the message for comparison
        message_key = json.dumps(message_dict, sort_keys=True)
        
        # Check if this exact message was just queued
        if _last_queued_message == message_key:
            # Duplicate message, skip it
            return
        
        # Update last queued message
        _last_queued_message = message_key
    
    # If we have a server loop, use it to queue the message
    if _server_loop and _server_loop.is_running():
        try:
            asyncio.run_coroutine_threadsafe(_message_queue.put(message_dict), _server_loop)
        except Exception as e:
            logging.error(f"[BRIDGE] Error queuing message: {e}")
    else:
        # Fallback: try direct send (may not work if called from wrong thread)
        logging.debug("[BRIDGE] Server loop not available, message may be delayed")

def update_state(state: str, recognized_text: str = None, speaking_text: str = None):
    """Update assistant state and broadcast to all connected overlays (with thread-safe deduplication and debouncing)"""
    global current_state, _last_sent_state, _last_update_time
    import time
    
    # Normalize None values for comparison
    normalized_recognized = recognized_text if recognized_text is not None else None
    normalized_speaking = speaking_text if speaking_text is not None else None
    
    current_time = time.time()
    
    # Thread-safe state update with deduplication
    with _state_lock:
        # Update internal state
        current_state = {
            "state": state,
            "recognized_text": normalized_recognized,
            "speaking_text": normalized_speaking
        }
        
        # Check if state actually changed (prevent duplicate broadcasts)
        # Compare with normalized values
        last_recognized = _last_sent_state.get("recognized_text")
        last_speaking = _last_sent_state.get("speaking_text")
        
        state_changed = (
            _last_sent_state.get("state") != state or
            last_recognized != normalized_recognized or
            last_speaking != normalized_speaking
        )
        
        if not state_changed:
            # State hasn't changed, don't send duplicate message
            return
        
        # Update last sent state and timestamp
        _last_sent_state = {
            "state": state,
            "recognized_text": normalized_recognized,
            "speaking_text": normalized_speaking
        }
        _last_update_time = current_time
    
    # Broadcast outside lock to avoid blocking
    message = {
        "type": "state_update",
        "state": state,
        "recognized_text": normalized_recognized,
        "speaking_text": normalized_speaking
    }
    logging.debug(f"[BRIDGE] Broadcasting state_update: {message}")
    _broadcast_message(message)

def send_voice_recognized(text: str):
    """Send voice recognition result to overlay"""
    _broadcast_message({
        "type": "voice_recognized",
        "text": text
    })

def send_speaking(text: str, duration: float = 2.0):
    """Send speaking state to overlay with duration"""
    _broadcast_message({
        "type": "speaking",
        "text": text,
        "duration": duration  # Pass duration to frontend
    })

async def handle_client(websocket):
    """Handle WebSocket client connection"""
    connected_clients.add(websocket)
    logging.info(f"[BRIDGE] Overlay connected. Total clients: {len(connected_clients)}")
    
    # Send current state immediately (don't update _last_sent_state here, 
    # as this is just for the new client connection)
    try:
        await websocket.send(json.dumps({
            "type": "state_update",
            **current_state
        }))
    except Exception as e:
        logging.error(f"[BRIDGE] Error sending initial state: {e}")
    
    try:
        async for message in websocket:
            try:
                data = json.loads(message)
                
                if data.get("type") == "command":
                    command = data.get("command")
                    logging.info(f"[BRIDGE] Received command from overlay: {command}")
                    
                    # Import and execute command
                    try:
                        from logic import process_command
                        from speaker import speak
                        response = process_command(command)
                        
                        # Speak the response (this will also notify overlay via notify_speaking)
                        if response:
                            speak(response)
                        
                        # Send response back via WebSocket as well
                        await websocket.send(json.dumps({
                            "type": "response",
                            "text": response
                        }))
                    except Exception as e:
                        logging.error(f"[BRIDGE] Error processing command: {e}")
                        await websocket.send(json.dumps({
                            "type": "response",
                            "text": "Error processing command"
                        }))
                    
            except json.JSONDecodeError:
                logging.error(f"[BRIDGE] Invalid JSON from client: {message}")
            except Exception as e:
                logging.error(f"[BRIDGE] Error handling message: {e}")
                
    except websockets.exceptions.ConnectionClosed:
        pass
    except Exception as e:
        logging.error(f"[BRIDGE] Connection error: {e}")
    finally:
        connected_clients.discard(websocket)
        logging.info(f"[BRIDGE] Overlay disconnected. Total clients: {len(connected_clients)}")

async def start_server():
    """Start WebSocket server"""
    global _message_queue
    # Initialize broadcast worker
    _message_queue = asyncio.Queue()
    _ensure_broadcast_worker(asyncio.get_event_loop())
    
    server = await websockets.serve(handle_client, "localhost", 8765)
    logging.info("[BRIDGE] WebSocket server started on ws://localhost:8765")
    await server.wait_closed()

def run_bridge():
    """Run WebSocket bridge in background thread"""
    def run():
        asyncio.run(start_server())
    
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    logging.info("[BRIDGE] WebSocket bridge thread started")
    return thread

# Integration functions for agent.py
def notify_listening():
    """Call this when FRIDAY starts listening"""
    logging.info("[BRIDGE] Notifying listening state")
    update_state("listening")
    print(f"[BRIDGE] State updated to: listening")

def notify_processing():
    """Call this when FRIDAY is processing a command"""
    logging.info("[BRIDGE] Notifying processing state")
    update_state("processing")
    print(f"[BRIDGE] State updated to: processing")

def notify_speaking(text: str, duration: float = 2.0):
    """Call this when FRIDAY is speaking"""
    logging.info(f"[BRIDGE] Notifying speaking state (duration: {duration}s)")
    update_state("speaking", speaking_text=text)
    send_speaking(text, duration)
    print(f"[BRIDGE] State updated to: speaking")

def send_speaking_batch(text_batch: str, batch_index: int, total_batches: int):
    """Send a single batch of speaking text for synchronized display"""
    _broadcast_message({
        "type": "speaking_batch",
        "text": text_batch,
        "batch_index": batch_index,
        "total_batches": total_batches
    })

def notify_idle():
    """Call this when FRIDAY returns to idle"""
    # Explicitly clear speaking and recognized text when going to idle
    logging.info("[BRIDGE] Notifying idle state (clearing speaking text)")
    update_state("idle", recognized_text=None, speaking_text=None)
    print(f"[BRIDGE] State updated to: idle")

def notify_voice_recognized(text: str):
    """Call this when voice is recognized"""
    send_voice_recognized(text)
