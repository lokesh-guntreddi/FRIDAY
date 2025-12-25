import tkinter as tk
from tkinter import scrolledtext
import logging

root = None
status_label = None
mode_label = None
entry = None
history_text = None

# Assistant instance injected from main.py
assistant = None

def set_assistant(inst):
    global assistant
    assistant = inst

def set_status(text):
    if status_label:
        status_label.config(text=text)
        status_label.update_idletasks()

def set_mode(mode_name):
    if mode_label:
        mode_label.config(text=f"Mode: {mode_name}")
        mode_label.update_idletasks()

def update_history(text):
    if history_text:
        history_text.insert(tk.END, text + "\n")
        history_text.see(tk.END)

def on_enter(event=None):
    """
    Text input behaves EXACTLY like voice input.
    Uses the SAME pipeline.
    """
    text = entry.get().strip()
    if not text:
        return

    entry.delete(0, tk.END)

    if assistant:
        try:
            # Log GUI command similar to voice commands for debugging
            logging.info(f"[GUI] Command: {text}")
            print(f"[GUI] Command: {text}")  # Also print to match voice command format
            assistant.process_command(text)
        except Exception as e:
            logging.error(f"GUI input error: {e}")

def start_ui():
    global root, status_label, mode_label, entry, history_text

    root = tk.Tk()
    root.title("FRIDAY Assistant")
    root.geometry("520x420")
    root.resizable(False, False)
    root.configure(bg="#0d1117")

    # ---------------- STATUS ----------------
    status_label = tk.Label(
        root,
        text="● Listening",
        font=("Segoe UI", 18, "bold"),
        fg="#00ff41",
        bg="#0d1117"
    )
    status_label.pack(pady=10)

    # ---------------- MODE ----------------
    mode_label = tk.Label(
        root,
        text="Mode: Hybrid",
        font=("Segoe UI", 12),
        fg="#8888ff",
        bg="#0d1117"
    )
    mode_label.pack(pady=5)

    # ---------------- HISTORY ----------------
    history_text = scrolledtext.ScrolledText(
        root,
        height=10,
        font=("Segoe UI", 10),
        fg="white",
        bg="#1e1e1e"
    )
    history_text.pack(pady=10, padx=20, fill=tk.X)

    # ---------------- INPUT ----------------
    input_frame = tk.Frame(root, bg="#0d1117")
    input_frame.pack(pady=10, fill=tk.X, padx=20)

    entry = tk.Entry(
        input_frame,
        font=("Segoe UI", 14),
        fg="white",
        bg="#1e1e1e",
        relief=tk.FLAT
    )
    entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
    entry.bind("<Return>", on_enter)

    send_btn = tk.Button(
        input_frame,
        text="Send",
        font=("Segoe UI", 10),
        bg="#00ff41",
        fg="black",
        relief=tk.FLAT,
        command=on_enter
    )
    send_btn.pack(side=tk.RIGHT, padx=10)

    # ---------------- MODE BUTTONS ----------------
    modes_frame = tk.Frame(root, bg="#0d1117")
    modes_frame.pack(pady=5)

    def switch_mode(mode):
        if assistant:
            assistant.process_command(f"switch to {mode} mode")

    for mode in ["hybrid", "desktop", "chat"]:
        btn = tk.Button(
            modes_frame,
            text=mode.capitalize(),
            command=lambda m=mode: switch_mode(m)
        )
        btn.pack(side=tk.LEFT, padx=5)

    root.mainloop()
