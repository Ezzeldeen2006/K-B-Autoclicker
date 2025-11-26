import tkinter as tk
from tkinter import ttk, messagebox
from pynput import keyboard, mouse
from pynput.keyboard import Controller as KeyboardController
from pynput.mouse import Controller as MouseController, Button
import threading
import time


class UltimateAutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("Keyboard & Mouse AutoClicker")
        self.root.geometry("500x600")
        self.root.resizable(False, False)

        # Controllers
        self.keyboard_controller = KeyboardController()
        self.mouse_controller = MouseController()

        # State
        self.is_running = False
        self.listener = None
        self.threads = []

        # --- Variables ---
        # Master
        self.master_hotkey_var = tk.StringVar(value="-")

        # Keyboard
        self.kb_enabled_var = tk.BooleanVar(value=True)
        self.seq_var = tk.StringVar(value="4,5,3,2")
        self.seq_delay_var = tk.DoubleVar(value=3.0)
        self.spam_key_var = tk.StringVar(value="1")
        self.spam_delay_var = tk.DoubleVar(value=0.1)

        # Mouse
        self.ms_enabled_var = tk.BooleanVar(value=True)
        self.ms_button_var = tk.StringVar(value="Left")
        self.ms_type_var = tk.StringVar(value="Single")
        self.ms_delay_var = tk.DoubleVar(value=1.0)

        self.setup_ui()
        self.start_listener()

    def setup_ui(self):
        # Style
        style = ttk.Style()
        style.configure("Bold.TLabel", font=("Segoe UI", 10, "bold"))
        style.configure("Status.TLabel", font=("Segoe UI", 12, "bold"))

        # 1. Header & Status (Always Visible)
        top_frame = tk.Frame(self.root, bg="#2c3e50", pady=10)
        top_frame.pack(fill=tk.X)

        tk.Label(
            top_frame,
            text="⚡ AutoClicker",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="#2c3e50",
        ).pack()

        self.status_label = tk.Label(
            top_frame,
            text="● SYSTEM STOPPED",
            font=("Arial", 12, "bold"),
            fg="#e74c3c",
            bg="#2c3e50",
        )
        self.status_label.pack(pady=5)

        # 2. Main Tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- Tab 1: General & Controls ---
        tab_gen = ttk.Frame(notebook)
        notebook.add(tab_gen, text=" ⚙️ Controls ")
        self.build_general_tab(tab_gen)

        # --- Tab 2: Keyboard Settings ---
        tab_kb = ttk.Frame(notebook)
        notebook.add(tab_kb, text=" ⌨️ Keyboard ")
        self.build_keyboard_tab(tab_kb)

        # --- Tab 3: Mouse Settings ---
        tab_ms = ttk.Frame(notebook)
        notebook.add(tab_ms, text=" 🖱️ Mouse ")
        self.build_mouse_tab(tab_ms)

        # 3. Footer
        tk.Label(
            self.root, text="Press Hotkey to toggle ALL enabled modules", fg="grey"
        ).pack(side=tk.BOTTOM, pady=5)

    def build_general_tab(self, parent):
        frame = tk.LabelFrame(parent, text="Master Configuration", padx=15, pady=15)
        frame.pack(fill=tk.X, padx=10, pady=10)

        # Enabled Modules
        tk.Label(frame, text="Active Modules:", font=("Arial", 10, "bold")).pack(
            anchor="w"
        )
        tk.Checkbutton(
            frame,
            text="Enable Keyboard Clicker",
            variable=self.kb_enabled_var,
            fg="#2980b9",
        ).pack(anchor="w")
        tk.Checkbutton(
            frame,
            text="Enable Mouse Clicker",
            variable=self.ms_enabled_var,
            fg="#d35400",
        ).pack(anchor="w")

        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=10)

        # Hotkey
        hk_frame = tk.Frame(frame)
        hk_frame.pack(fill=tk.X)
        tk.Label(hk_frame, text="Master Hotkey:").pack(side=tk.LEFT)
        self.hk_entry = tk.Entry(
            hk_frame,
            textvariable=self.master_hotkey_var,
            width=5,
            font=("Arial", 12, "bold"),
            justify="center",
            bg="#ffeaa7",
        )
        self.hk_entry.pack(side=tk.LEFT, padx=10)

        # Big Button
        self.toggle_btn = tk.Button(
            parent,
            text="START SYSTEM",
            bg="#2ecc71",
            fg="white",
            font=("Arial", 14, "bold"),
            height=2,
            command=self.toggle_system,
        )
        self.toggle_btn.pack(fill=tk.X, padx=10, pady=20)

    def build_keyboard_tab(self, parent):
        # Sequence
        seq_frame = tk.LabelFrame(parent, text="Key Sequence", padx=10, pady=10)
        seq_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(seq_frame, text="Keys (comma sep):").pack(anchor="w")
        tk.Entry(seq_frame, textvariable=self.seq_var).pack(fill=tk.X)

        tk.Label(seq_frame, text="Loop Delay (s):").pack(anchor="w", pady=(5, 0))
        tk.Spinbox(
            seq_frame, from_=0.1, to=60, increment=0.1, textvariable=self.seq_delay_var
        ).pack(fill=tk.X)

        # Spam
        spam_frame = tk.LabelFrame(parent, text="Single Key Spam", padx=10, pady=10)
        spam_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(spam_frame, text="Key:").pack(anchor="w")
        tk.Entry(spam_frame, textvariable=self.spam_key_var).pack(fill=tk.X)

        tk.Label(spam_frame, text="Spam Delay (s):").pack(anchor="w", pady=(5, 0))
        tk.Spinbox(
            spam_frame,
            from_=0.01,
            to=60,
            increment=0.01,
            textvariable=self.spam_delay_var,
        ).pack(fill=tk.X)

    def build_mouse_tab(self, parent):
        ms_frame = tk.LabelFrame(parent, text="Click Configuration", padx=10, pady=10)
        ms_frame.pack(fill=tk.X, padx=10, pady=10)

        # Button
        tk.Label(ms_frame, text="Button:").pack(anchor="w")
        ttk.Combobox(
            ms_frame,
            values=["Left", "Right", "Middle"],
            textvariable=self.ms_button_var,
            state="readonly",
        ).pack(fill=tk.X)

        # Type (Single/Double) - TAKEN FROM YOUR CODE
        tk.Label(ms_frame, text="Click Type:").pack(anchor="w", pady=(5, 0))
        type_frame = tk.Frame(ms_frame)
        type_frame.pack(fill=tk.X)
        tk.Radiobutton(
            type_frame, text="Single", variable=self.ms_type_var, value="Single"
        ).pack(side=tk.LEFT)
        tk.Radiobutton(
            type_frame, text="Double", variable=self.ms_type_var, value="Double"
        ).pack(side=tk.LEFT, padx=10)

        # Delay
        tk.Label(ms_frame, text="Interval (s):").pack(anchor="w", pady=(5, 0))
        tk.Spinbox(
            ms_frame, from_=0.01, to=60, increment=0.1, textvariable=self.ms_delay_var
        ).pack(fill=tk.X)

    # --- Core Logic ---

    def safe_sleep(self, duration):
        """Allows threads to stop immediately during sleep."""
        end = time.time() + duration
        while time.time() < end:
            if not self.is_running:
                return False
            time.sleep(0.01)
        return True

    def run_keyboard(self):
        """The Keyboard Logic Thread."""
        seq_str = self.seq_var.get()
        seq_keys = [k.strip() for k in seq_str.split(",") if k.strip()]
        spam_key = self.spam_key_var.get()

        # Determine delays safely
        try:
            seq_delay = float(self.seq_delay_var.get())
        except:
            seq_delay = 3.0
        try:
            spam_delay = float(self.spam_delay_var.get())
        except:
            spam_delay = 0.1

        last_seq_time = 0
        last_spam_time = 0

        while self.is_running:
            current_time = time.time()

            # Handle Sequence
            if seq_keys and (current_time - last_seq_time >= seq_delay):
                for k in seq_keys:
                    if not self.is_running:
                        break
                    self.keyboard_controller.press(k)
                    self.keyboard_controller.release(k)
                    time.sleep(0.05)
                last_seq_time = time.time()

            # Handle Spam
            if spam_key and (current_time - last_spam_time >= spam_delay):
                self.keyboard_controller.press(spam_key)
                self.keyboard_controller.release(spam_key)
                last_spam_time = time.time()

            time.sleep(0.01)  # CPU saver

    def run_mouse(self):
        """The Mouse Logic Thread."""
        btn_map = {"Left": Button.left, "Right": Button.right, "Middle": Button.middle}
        btn = btn_map.get(self.ms_button_var.get(), Button.left)
        is_double = self.ms_type_var.get() == "Double"

        try:
            delay = float(self.ms_delay_var.get())
        except:
            delay = 1.0

        while self.is_running:
            clicks = 2 if is_double else 1
            self.mouse_controller.click(btn, clicks)

            if not self.safe_sleep(delay):
                break

    def toggle_system(self):
        if self.is_running:
            self.stop_system()
        else:
            self.start_system()

    def start_system(self):
        # Check if anything is enabled
        if not self.kb_enabled_var.get() and not self.ms_enabled_var.get():
            messagebox.showwarning(
                "Oops",
                "Enable at least one module (Keyboard or Mouse) in the Controls tab!",
            )
            return

        self.is_running = True
        self.status_label.config(text="● SYSTEM RUNNING", fg="#2ecc71")
        self.toggle_btn.config(text="STOP SYSTEM", bg="#e74c3c")

        # Lock Inputs
        self.hk_entry.config(state="disabled")

        # Launch Threads based on Checkboxes
        if self.kb_enabled_var.get():
            t = threading.Thread(target=self.run_keyboard, daemon=True)
            t.start()

        if self.ms_enabled_var.get():
            t = threading.Thread(target=self.run_mouse, daemon=True)
            t.start()

    def stop_system(self):
        self.is_running = False
        self.status_label.config(text="● SYSTEM STOPPED", fg="#e74c3c")
        self.toggle_btn.config(text="START SYSTEM", bg="#2ecc71")
        self.hk_entry.config(state="normal")

    def on_press(self, key):
        hotkey = self.master_hotkey_var.get()
        if not hotkey:
            return

        try:
            if hasattr(key, "char") and key.char == hotkey:
                self.root.after(0, self.toggle_system)
            elif hasattr(key, "name") and key.name == hotkey:
                self.root.after(0, self.toggle_system)
        except:
            pass

    def start_listener(self):
        self.listener = keyboard.Listener(on_press=self.on_press)
        self.listener.start()

    def on_closing(self):
        self.is_running = False
        if self.listener:
            self.listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = UltimateAutoClicker(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
