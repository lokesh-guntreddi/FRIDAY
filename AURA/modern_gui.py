"""
Modern Floating Voice Assistant UI
- Small circular button (always on top)
- State-based colors and animations
- Click to toggle input field
- ChatGPT/Gemini-style design
- Smooth animations using threading
"""

import tkinter as tk
from tkinter import ttk
import math
import threading
import time
import logging

# Global state
root = None
assistant = None
is_input_open = False
current_state = "idle"  # idle, listening, speaking, processing
drag_start_pos = None
click_time = None

# Colors for different states
COLORS = {
    "idle": "#6366f1",      # Indigo (default)
    "listening": "#10b981",  # Green (listening)
    "speaking": "#3b82f6",   # Blue (speaking)
    "processing": "#f59e0b"  # Amber (processing)
}

# Animation variables
pulse_animation_id = None
animation_running = False


def set_assistant(inst):
    """Set the assistant instance"""
    global assistant
    assistant = inst


def set_status(state):
    """Update the UI state (idle, listening, speaking, processing)"""
    global current_state
    current_state = state.lower()
    if root:
        update_circle_color()


def update_circle_color():
    """Update circle color based on current state with smooth transition"""
    if not root or not hasattr(root, 'circle_canvas'):
        return
    
    target_color = COLORS.get(current_state, COLORS["idle"])
    
    # Update circle color
    if hasattr(root, 'circle_id'):
        root.circle_canvas.itemconfig(root.circle_id, fill=target_color, outline=target_color)
        root.current_color = target_color
    
    # Start/stop pulse animation
    if current_state in ["listening", "speaking"]:
        start_pulse_animation()
    else:
        stop_pulse_animation()


def start_pulse_animation():
    """Start pulsing animation using threading for smoother effect"""
    global animation_running
    
    if animation_running:
        return
    
    animation_running = True
    
    def pulse_loop():
        global animation_running
        pulse_time = 0
        
        while animation_running and root and root.winfo_exists():
            if current_state not in ["listening", "speaking"]:
                animation_running = False
                break
            
            pulse_time += 0.1
            canvas = root.circle_canvas
            x, y = 50, 50
            base_radius = 30
            
            # Clear previous pulse rings
            canvas.delete("pulse")
            
            # Create pulse rings
            for i in range(2):
                offset = pulse_time + (i * 0.7)
                pulse_radius = base_radius + math.sin(offset * 2) * 12
                alpha = max(0.2, 1 - ((offset * 0.5) % 2))
                
                if alpha > 0.2:
                    color = root.current_color
                    # Create semi-transparent pulse ring
                    canvas.create_oval(
                        x - pulse_radius, y - pulse_radius,
                        x + pulse_radius, y + pulse_radius,
                        fill="", outline=color,
                        width=2, tags="pulse"
                    )
            
            time.sleep(0.05)  # Smooth animation
    
    threading.Thread(target=pulse_loop, daemon=True).start()


def stop_pulse_animation():
    """Stop pulsing animation"""
    global animation_running
    animation_running = False
    if root and hasattr(root, 'circle_canvas'):
        root.circle_canvas.delete("pulse")


def show_speaking_visual(text, duration=2.0):
    """Show speaking visual that dissolves after duration"""
    if not root or not hasattr(root, 'speaking_label'):
        return
    
    # Set speaking state
    set_status("speaking")
    
    # Show text (truncate if too long)
    display_text = text[:50] + "..." if len(text) > 50 else text
    root.speaking_label.config(text=display_text)
    root.speaking_label.place(x=70, y=15)
    
    # Fade out after duration
    def fade_out_after():
        time.sleep(duration)
        if root and root.winfo_exists():
            root.speaking_label.place_forget()
            set_status("idle")
    
    threading.Thread(target=fade_out_after, daemon=True).start()


def toggle_input(event=None):
    """Toggle input field visibility"""
    global is_input_open
    
    if not root:
        return
    
    logging.info(f"[GUI] Toggling input: {not is_input_open}")
    is_input_open = not is_input_open
    
    if is_input_open:
        show_input_field()
    else:
        hide_input_field()


def show_input_field():
    """Show input field with smooth slide animation"""
    if not root or not hasattr(root, 'input_frame'):
        return
    
    logging.info("[GUI] Showing input field")
    
    # Make input frame visible immediately
    root.input_frame.place(x=10, y=90, width=180)
    root.input_frame.lift()  # Bring to front
    
    # Simple animation using root.after
    def animate_in(step=0):
        if step <= 20 and root and root.winfo_exists():
            y_pos = 50 + (90 - 50) * (step / 20)
            root.input_frame.place(y=y_pos)
            if step < 20:
                root.after(10, lambda: animate_in(step + 1))
            else:
                root.input_entry.focus()
    
    animate_in()


def hide_input_field():
    """Hide input field with smooth slide animation"""
    if not root or not hasattr(root, 'input_frame'):
        return
    
    logging.info("[GUI] Hiding input field")
    
    # Animate slide out using root.after
    def animate_out(step=0):
        if step <= 20 and root and root.winfo_exists():
            y_pos = 90 - (90 - 50) * (step / 20)
            root.input_frame.place(y=y_pos)
            if step < 20:
                root.after(10, lambda: animate_out(step + 1))
            else:
                root.input_frame.place_forget()
    
    animate_out()


def on_send():
    """Handle send button click"""
    if not root or not hasattr(root, 'input_entry'):
        return
    
    text = root.input_entry.get().strip()
    if not text:
        return
    
    # Show what user said
    show_user_input(text)
    
    root.input_entry.delete(0, tk.END)
    
    if assistant:
        try:
            logging.info(f"[GUI] Command: {text}")
            print(f"[GUI] Command: {text}")
            assistant.process_command(text)
        except Exception as e:
            logging.error(f"GUI input error: {e}")


def show_user_input(text):
    """Show user's input command"""
    if not root or not hasattr(root, 'user_input_label'):
        return
    
    root.user_input_label.config(text=f"You: {text[:40]}")
    root.user_input_label.place(x=70, y=15)
    
    # Hide after 2 seconds
    def hide_after():
        time.sleep(2.0)
        if root and root.winfo_exists():
            root.user_input_label.place_forget()
    
    threading.Thread(target=hide_after, daemon=True).start()


def on_enter_key(event):
    """Handle Enter key press"""
    on_send()


def on_circle_click(event):
    """Handle circle button click"""
    # Simple click handler - just toggle input
    toggle_input(event)


def on_circle_release(event):
    """Handle circle button release"""
    # This helps distinguish click from drag
    pass


def create_circle_button(parent):
    """Create the circular button"""
    canvas = tk.Canvas(
        parent,
        width=100,
        height=100,
        bg="#1a1a1a",
        highlightthickness=0,
        borderwidth=0
    )
    canvas.pack()
    
    # Draw circle
    x, y = 50, 50
    radius = 30
    circle_id = canvas.create_oval(
        x - radius, y - radius,
        x + radius, y + radius,
        fill=COLORS["idle"],
        outline=COLORS["idle"],
        width=0
    )
    
    # Add microphone icon (modern design)
    # Outer circle
    canvas.create_oval(
        x - 15, y - 15,
        x + 15, y + 15,
        fill="white",
        outline="white",
        width=0
    )
    # Inner dot
    canvas.create_oval(
        x - 8, y - 8,
        x + 8, y + 8,
        fill=COLORS["idle"],
        outline=COLORS["idle"],
        width=0
    )
    
    # Make clickable - use ButtonRelease to avoid drag conflicts
    canvas.bind("<Button-1>", lambda e: None)  # Prevent default
    canvas.bind("<ButtonRelease-1>", on_circle_click)  # Handle click on release
    canvas.bind("<Enter>", lambda e: canvas.config(cursor="hand2"))
    canvas.bind("<Leave>", lambda e: canvas.config(cursor=""))
    
    return canvas, circle_id


def start_ui():
    """Start the modern floating UI"""
    global root
    
    root = tk.Tk()
    root.title("FRIDAY")
    root.geometry("200x250")
    root.resizable(False, False)
    
    # Make window always on top
    root.attributes("-topmost", True)
    
    # Remove window decorations (frameless)
    root.overrideredirect(True)
    
    # Set window background (transparent-like dark)
    root.configure(bg="#1a1a1a")
    
    # Position window (bottom right corner)
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    window_width = 200
    window_height = 250
    x = screen_width - window_width - 20
    y = screen_height - window_height - 80
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    # Make window draggable (only on empty areas)
    def start_drag(event):
        # Only drag if clicking on background, not on circle
        if event.widget == root:
            root.x = event.x
            root.y = event.y
    
    def drag(event):
        if event.widget == root:
            x = root.winfo_x() + event.x - root.x
            y = root.winfo_y() + event.y - root.y
            root.geometry(f"+{x}+{y}")
    
    # Bind drag only to root, not to circle
    root.bind("<Button-1>", start_drag)
    root.bind("<B1-Motion>", drag)
    
    # Main container
    main_frame = tk.Frame(root, bg="#1a1a1a")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Create circle button
    circle_canvas, circle_id = create_circle_button(main_frame)
    root.circle_canvas = circle_canvas
    root.circle_id = circle_id
    root.circle_size = 60
    root.current_color = COLORS["idle"]
    
    # User input label (shows what user types)
    user_input_label = tk.Label(
        root,
        text="",
        font=("Segoe UI", 9),
        fg="#10b981",
        bg="#1a1a1a",
        wraplength=160,
        justify=tk.LEFT,
        relief=tk.FLAT,
        padx=8,
        pady=4
    )
    root.user_input_label = user_input_label
    
    # Speaking label (shows FRIDAY's response)
    speaking_label = tk.Label(
        root,
        text="",
        font=("Segoe UI", 9),
        fg="white",
        bg="#2a2a2a",
        wraplength=160,
        justify=tk.LEFT,
        relief=tk.FLAT,
        padx=8,
        pady=4,
        borderwidth=0
    )
    root.speaking_label = speaking_label
    
    # Input frame (rounded, modern design) - Hidden by default
    input_frame = tk.Frame(
        root,
        bg="#2a2a2a",
        relief=tk.FLAT,
        borderwidth=0
    )
    root.input_frame = input_frame
    
    # Input entry (rounded, modern)
    input_entry = tk.Entry(
        input_frame,
        font=("Segoe UI", 10),
        fg="white",
        bg="#3a3a3a",
        relief=tk.FLAT,
        insertbackground="white",
        borderwidth=0,
        highlightthickness=1,
        highlightbackground="#6366f1",
        highlightcolor="#6366f1"
    )
    input_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
    input_entry.bind("<Return>", on_enter_key)
    root.input_entry = input_entry
    
    # Send button (modern, rounded)
    send_btn = tk.Button(
        input_frame,
        text="→",
        font=("Segoe UI", 14, "bold"),
        bg="#6366f1",
        fg="white",
        relief=tk.FLAT,
        borderwidth=0,
        cursor="hand2",
        command=on_send,
        width=2,
        height=1
    )
    send_btn.pack(side=tk.RIGHT, padx=(0, 8), pady=8)
    
    # Initial state
    set_status("idle")
    
    # Start main loop
    root.mainloop()


def update_history(text):
    """Update history (for compatibility)"""
    # In modern UI, we show speaking visual instead
    if "Friday:" in text or "FRIDAY:" in text or text.startswith("Friday:"):
        response = text.split(":", 1)[-1].strip()
        if response:
            show_speaking_visual(response, duration=2.0)
    elif text and not text.startswith("You:"):
        # Any response text (not user input)
        show_speaking_visual(text, duration=2.0)


def set_mode(mode_name):
    """Set mode (for compatibility)"""
    # Mode can be shown in tooltip or status
    pass
