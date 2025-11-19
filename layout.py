'''
import tkinter as tk
from tkinter import Toplevel
import tkinter.font as tkfont
from pyautogui import size
from assistant import speak
from threading import Thread
from hand_gesture import main
# Color palette (centralized color variables)

# Base / backgrounds
WHITE = "#1F1F1F"                     # plain white (used for text on dark backgrounds)
BG = WHITE                            # main content background color

# Navigation / header
NAV_BG = "#1a1a2e"                   # dark navbar background
ACCENT = "#00d4ff"                   # primary accent color (links, highlights)

# Navigation button colors
NAV_BTN_BG = "#16213e"               # nav button normal background
NAV_BTN_HOVER = "#0f3460"            # nav button hover background
NAV_BTN_FG = "white"                     # nav button text color

# Text / secondary
SUBTEXT = "#a0aec0"                  # secondary/subtle text color

# Primary buttons
BTN_BG = ACCENT                        # primary button background (uses accent)
BTN_ACTIVE_BG = "#00b8d4"             # primary button active/pressed background
BTN_TEXT_DARK = "#0f0f1e"             # dark text used on bright buttons

# Camera / test window
CAM_FRAME_BG = "#0f0f1e"              # camera placeholder background (dark)
TEST_WIN_BG = NAV_BG                    # test window background (match navbar)
CLOSE_BTN_BG = "#ff4757"              # close/destructive button color

# Toggle control colors
TOGGLE_OFF = "#de2e2e"                # color for toggle OFF state
TOGGLE_ON = ACCENT                      # color for toggle ON state (uses accent)

HEIGHT,WIDTH = size()


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gesture Control App")
        self.geometry(f"{HEIGHT}x{WIDTH}")
        self.config(bg=BG)
        
        Thread(target=speak,args=('Hi Guys, Iam your desktop assistant',),daemon=True).start()
        self.test_window = None
        
        # Set PNG icon
        self.set_window_icon("icon.png")  # Replace with your PNG file path
        
        # ... rest of your code remains the same ...
    
    def set_window_icon(self, icon_path):
        """Set window icon from PNG file"""
        try:
            icon = tk.PhotoImage(file=icon_path)
            self.iconphoto(True, icon)  # True = use for all future windows
            print(f"✓ Successfully loaded icon: {icon_path}")
        except Exception as e:
            print(f"⚠️ Could not load icon: {e}")
        # Ensure navbar exists before adding navbar widgets
        self.navbar = tk.Frame(self, bg=NAV_BG)
        # use relative width so navbar scales with window
        self.navbar.place(x=0, y=0, relwidth=0.18, relheight=1)

        # Navbar title
        navbar_title = tk.Label(
            self.navbar, 
            text="GESTURE\nCONTROL", 
            font=("Segoe UI", 12, "bold"),
            fg=ACCENT,
            bg=NAV_BG,
            justify="center"
        )
        navbar_title.pack(pady=20)

        # Separator
        separator = tk.Frame(self.navbar, bg=ACCENT, height=2)
        separator.pack(fill="x", padx=10, pady=10)

        # Buttons in navbar
        self.create_nav_button("Gesture Control", self.show_gesture_page)
        self.create_nav_button("About Us", self.show_about_page)

        # Main container (responsive)
        self.container = tk.Frame(self, bg=BG)
        self.container.place(relx=0.18, rely=0, relwidth=0.82, relheight=1)

        # Pages
        self.gesture_page = GesturePage(self.container, self)
        self.about_page = AboutPage(self.container)

        self.show_gesture_page()

        # Bind container resize to update responsive elements
        self.container.bind("<Configure>", self.on_container_resize)

    def on_container_resize(self, event):
        # Called whenever main container is resized; forward sizes to pages
        try:
            w = event.width
            h = event.height
        except Exception:
            w = self.container.winfo_width()
            h = self.container.winfo_height()

        if hasattr(self.gesture_page, "on_resize"):
            self.gesture_page.on_resize(w, h)
        if hasattr(self.about_page, "on_resize"):
            self.about_page.on_resize(w, h)

    def create_nav_button(self, text, command):
        btn = tk.Button(
            self.navbar,
            text=text,
            font=("Segoe UI", 11, "bold"),
            fg=NAV_BTN_FG,
            bg=NAV_BTN_BG,
            activebackground=NAV_BTN_HOVER,
            activeforeground=ACCENT,
            bd=0,
            relief="flat",
            command=command,
            padx=10,
            pady=15,
            cursor="hand2"
        )
        btn.pack(fill="x", pady=5, padx=8)
        
        # Hover effect
        def on_enter(event):
            btn.config(bg=NAV_BTN_HOVER)
        
        def on_leave(event):
            btn.config(bg=NAV_BTN_BG)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    def show_gesture_page(self):
        self.clear_container()
        self.gesture_page.pack(fill="both", expand=True)

    def show_about_page(self):
        self.clear_container()
        self.about_page.pack(fill="both", expand=True)

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.pack_forget()


# -----------------------------------------
# Gesture Page
# -----------------------------------------
class GesturePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        # fonts (will be adjusted on resize)
        self.title_font = tkfont.Font(family="Segoe UI", size=28, weight="bold")
        self.subtitle_font = tkfont.Font(family="Segoe UI", size=11)
        self.btn_font = tkfont.Font(family="Segoe UI", size=13, weight="bold")

        # Title
        title = tk.Label(
            self,
            text="🎯 GESTURE CONTROL",
            font=self.title_font,
            fg=ACCENT,
            bg=BG
        )
        title.pack(pady=40, anchor="center")

        # Subtitle
        subtitle = tk.Label(
            self,
            text="Control your device with hand gestures",
            font=self.subtitle_font,
            fg=SUBTEXT,
            bg=BG
        )
        subtitle.pack(pady=(0, 60), anchor="center")

        # Toggle button centered (allow initial size)
        self.toggle_button = ToggleButton(self, command=self.toggle, size=150)
        self.toggle_button.pack(pady=30, anchor="center")

        # Test button centered
        self.btn_test = tk.Button(
            self,
            text="▶ TEST CAMERA",
            font=self.btn_font,
            width=18,
            bg=BTN_BG,
            fg=BTN_TEXT_DARK,
            bd=0,
            relief="flat",
            activebackground=BTN_ACTIVE_BG,
            activeforeground=BTN_TEXT_DARK,
            padx=20,
            pady=12,
            cursor="hand2",
            command=self.open_test_window
        )
        self.btn_test.pack(pady=30, anchor="center")

        # expose fonts/widgets for resizing
        self._title_label = title
        self._subtitle_label = subtitle
        self.toggle_state = True

    def on_resize(self, width, height):
        # Scale fonts and toggle size based on container size
        base_w, base_h = 720, 550
        scale = min(max(width / base_w, 0.5), 2.5)

        # Toggle size
        new_toggle = max(80, int(150 * scale))
        if hasattr(self, "toggle_button"):
            self.toggle_button.resize(new_toggle)

        # Update fonts
        new_title = max(12, int(28 * scale))
        new_sub = max(8, int(11 * scale))
        new_btn = max(8, int(13 * scale))

        try:
            self.title_font.configure(size=new_title)
            self.subtitle_font.configure(size=new_sub)
            self.btn_font.configure(size=new_btn)
            self.btn_test.config(font=self.btn_font)
        except Exception:
            pass

    def toggle(self, state):
        self.toggle_state = state
        status = "ON ✓" if state else "OFF ✗"
        print(f"Gesture Control: {status}")
        intro_text = """
Hello there, I am your personal desktop assistant, 
ready to make your computer experience, smoother and more efficient,
control your system, and help with various tasks, 
just use hand gestures, and watch the magic happen, 
let's get started, shall we?
"""
        if not state:
            from time import sleep
            Thread(target=speak, args=('Gesture control activated.',), daemon=True).start()
            sleep(1)
            Thread(target=speak, args=(intro_text,), daemon=True).start()
            sleep(1)
            Thread(target=speak, args=('Alright, let we ready your hand to control mouse.',), daemon=True).start()
            sleep(1)
            main()
        else:
            Thread(target=speak, args=('Gesture control deactivated',), daemon=True).start()

    def open_test_window(self):
        # Close existing test window if open
        if self.app.test_window is not None and self.app.test_window.winfo_exists():
            self.app.test_window.lift()
            self.app.test_window.focus()
            return
        
        # Create new test window
        test_win = Toplevel(self)
        test_win.title("📷 Camera Test Window")
        test_win.geometry("500x400")
        test_win.configure(bg=TEST_WIN_BG)
        test_win.resizable(False, False)
        
        # Add close handler
        def on_closing():
            self.app.test_window = None
            test_win.destroy()
        
        test_win.protocol("WM_DELETE_WINDOW", on_closing)
        self.app.test_window = test_win
        
        # Add content to test window
        test_label = tk.Label(
            test_win,
            text="📷 Camera Feed",
            font=("Segoe UI", 16, "bold"),
            bg=TEST_WIN_BG,
            fg=ACCENT
        )
        test_label.pack(pady=20)
        
        # Camera placeholder
        camera_frame = tk.Frame(test_win, bg=CAM_FRAME_BG, relief="solid", bd=1)
        camera_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        camera_placeholder = tk.Label(
            camera_frame,
            text="Camera Feed Display Area",
            font=("Segoe UI", 11),
            bg=CAM_FRAME_BG,
            fg=SUBTEXT
        )
        camera_placeholder.pack(expand=True)
        
        # Close button
        close_btn = tk.Button(
            test_win,
            text="✕ Close",
            font=("Segoe UI", 10, "bold"),
            bg=CLOSE_BTN_BG,
            fg=WHITE,
            bd=0,
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
            command=on_closing
        )
        close_btn.pack(pady=15)


# -----------------------------------------
# Round Toggle Button (Canvas-Based)
# -----------------------------------------
class ToggleButton(tk.Frame):
    def __init__(self, parent, command=None, size=150):
        super().__init__(parent, bg=BG)
        self.command = command
        self.state = True  # Change from False to True
        self.size = size

        # label font for the canvas text (will be updated on resize)
        self.label_font = tkfont.Font(family="Segoe UI", size=max(10, int(self.size * 0.13)), weight="bold")

        self.canvas = tk.Canvas(self, width=self.size, height=self.size, highlightthickness=0, bd=0, bg=BG)
        self.canvas.pack()

        # initial drawing - CHANGE THESE 3 LINES:
        pad = int(self.size * 0.1)
        self.circle = self.canvas.create_oval(pad, pad, self.size - pad, self.size - pad, fill=TOGGLE_ON, outline="")  # Change TOGGLE_OFF to TOGGLE_ON
        glow_pad = max(3, int(self.size * 0.07))
        self.glow = self.canvas.create_oval(pad - glow_pad, pad - glow_pad, self.size - pad + glow_pad, self.size - pad + glow_pad, outline=TOGGLE_ON, width=max(1, int(self.size * 0.02)))  # Change TOGGLE_OFF to TOGGLE_ON
        self.label = self.canvas.create_text(self.size // 2, self.size // 2, text="ON", fill=WHITE, font=self.label_font)  # Change "OFF" to "ON"

        self.canvas.bind("<Button-1>", self.toggle)
        self.canvas.bind("<Enter>", self.on_hover)
        self.canvas.bind("<Leave>", self.on_leave)

    def resize(self, size):
        # Resize the canvas and redraw elements proportionally
        self.size = size
        self.canvas.config(width=size, height=size)
        pad = int(size * 0.1)
        glow_pad = max(3, int(size * 0.07))
        self.canvas.coords(self.circle, pad, pad, size - pad, size - pad)
        self.canvas.coords(self.glow, pad - glow_pad, pad - glow_pad, size - pad + glow_pad, size - pad + glow_pad)
        try:
            self.canvas.itemconfig(self.glow, width=max(1, int(size * 0.02)))
        except Exception:
            pass
        new_font_size = max(10, int(size * 0.13))
        try:
            self.label_font.configure(size=new_font_size)
            self.canvas.itemconfig(self.label, font=self.label_font)
        except Exception:
            self.canvas.itemconfig(self.label, font=("Segoe UI", new_font_size, "bold"))
        self.canvas.coords(self.label, size // 2, size // 2)

    def on_hover(self, event):
        self.canvas.config(cursor="hand2")

    def on_leave(self, event):
        self.canvas.config(cursor="arrow")

    def toggle(self, event=None):
        self.state = not self.state

        if self.state:
            self.canvas.itemconfig(self.circle, fill=TOGGLE_ON)
            self.canvas.itemconfig(self.glow, outline=TOGGLE_ON)
            self.canvas.itemconfig(self.label, text="ON")
        else:
            self.canvas.itemconfig(self.circle, fill=TOGGLE_OFF)
            self.canvas.itemconfig(self.glow, outline=TOGGLE_OFF)
            self.canvas.itemconfig(self.label, text="OFF")

        if self.command:
            self.command(self.state)


# -----------------------------------------
# About Page
# -----------------------------------------
class AboutPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)

        # Title
        title = tk.Label(
            self,
            text="👋 About Us",
            font=("Segoe UI", 26, "bold"),
            fg=ACCENT,
            bg=BG
        )
        title.pack(pady=40)

        # Description
        description = tk.Label(
            self,
            text="Gesture Control Application\nControl your device with intuitive hand gestures",
            font=("Segoe UI", 12),
            fg=SUBTEXT,
            bg=BG,
            justify="center"
        )
        description.pack(pady=20)

        # Features
        features = [
            "✓ Real-time gesture recognition",
            "✓ Multi-gesture support",
            "✓ Low-latency response",
            "✓ Modern & intuitive UI"
        ]

        for feature in features:
            feature_label = tk.Label(
                self,
                text=feature,
                font=("Segoe UI", 11),
                fg=ACCENT,
                bg=BG
            )
            feature_label.pack(pady=5)


# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    app = App()
    app.mainloop()

'''
import tkinter as tk
from tkinter import Toplevel
import tkinter.font as tkfont
from pyautogui import size
from assistant import speak
from threading import Thread
from hand_gesture import FingerMouseController
import time

WHITE = "#1F1F1F"
BG = WHITE
NAV_BG = "#1a1a2e"
ACCENT = "#00d4ff"
NAV_BTN_BG = "#16213e"
NAV_BTN_HOVER = "#0f3460"
NAV_BTN_FG = "white"
SUBTEXT = "#a0aec0"
BTN_BG = ACCENT
BTN_ACTIVE_BG = "#00b8d4"
BTN_TEXT_DARK = "#0f0f1e"
CAM_FRAME_BG = "#0f0f1e"
TEST_WIN_BG = NAV_BG
CLOSE_BTN_BG = "#ff4757"
TOGGLE_OFF = "#de2e2e"
TOGGLE_ON = ACCENT

HEIGHT,WIDTH = size()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gesture Control App")
        self.geometry(f"{HEIGHT}x{WIDTH}")
        self.config(bg=BG)
        
        Thread(target=speak,args=('Hi Guys, Iam your desktop assistant',),daemon=True).start()
        self.test_window = None
        self.gesture_controller = None
        self.gesture_thread = None
        
        self.set_window_icon("icon.png")
        
        self.navbar = tk.Frame(self, bg=NAV_BG)
        self.navbar.place(x=0, y=0, relwidth=0.18, relheight=1)

        navbar_title = tk.Label(
            self.navbar, 
            text="GESTURE\nCONTROL", 
            font=("Segoe UI", 12, "bold"),
            fg=ACCENT,
            bg=NAV_BG,
            justify="center"
        )
        navbar_title.pack(pady=20)

        separator = tk.Frame(self.navbar, bg=ACCENT, height=2)
        separator.pack(fill="x", padx=10, pady=10)

        self.create_nav_button("Gesture Control", self.show_gesture_page)
        self.create_nav_button("About Us", self.show_about_page)

        self.container = tk.Frame(self, bg=BG)
        self.container.place(relx=0.18, rely=0, relwidth=0.82, relheight=1)

        self.gesture_page = GesturePage(self.container, self)
        self.about_page = AboutPage(self.container)

        self.show_gesture_page()

        self.container.bind("<Configure>", self.on_container_resize)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_closing(self):
        if self.gesture_controller:
            self.gesture_controller.stop_control()
        self.destroy()

    def on_container_resize(self, event):
        try:
            w = event.width
            h = event.height
        except Exception:
            w = self.container.winfo_width()
            h = self.container.winfo_height()

        if hasattr(self.gesture_page, "on_resize"):
            self.gesture_page.on_resize(w, h)
        if hasattr(self.about_page, "on_resize"):
            self.about_page.on_resize(w, h)

    def create_nav_button(self, text, command):
        btn = tk.Button(
            self.navbar,
            text=text,
            font=("Segoe UI", 11, "bold"),
            fg=NAV_BTN_FG,
            bg=NAV_BTN_BG,
            activebackground=NAV_BTN_HOVER,
            activeforeground=ACCENT,
            bd=0,
            relief="flat",
            command=command,
            padx=10,
            pady=15,
            cursor="hand2"
        )
        btn.pack(fill="x", pady=5, padx=8)
        
        def on_enter(event):
            btn.config(bg=NAV_BTN_HOVER)
        
        def on_leave(event):
            btn.config(bg=NAV_BTN_BG)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    def show_gesture_page(self):
        self.clear_container()
        self.gesture_page.pack(fill="both", expand=True)

    def show_about_page(self):
        self.clear_container()
        self.about_page.pack(fill="both", expand=True)

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.pack_forget()

    def set_window_icon(self, icon_path):
        try:
            icon = tk.PhotoImage(file=icon_path)
            self.iconphoto(True, icon)
            print(f"✓ Successfully loaded icon: {icon_path}")
        except Exception as e:
            print(f"⚠️ Could not load icon: {e}")

class GesturePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.title_font = tkfont.Font(family="Segoe UI", size=28, weight="bold")
        self.subtitle_font = tkfont.Font(family="Segoe UI", size=11)
        self.btn_font = tkfont.Font(family="Segoe UI", size=13, weight="bold")

        title = tk.Label(
            self,
            text="🎯 GESTURE CONTROL",
            font=self.title_font,
            fg=ACCENT,
            bg=BG
        )
        title.pack(pady=40, anchor="center")

        subtitle = tk.Label(
            self,
            text="Control your device with hand gestures",
            font=self.subtitle_font,
            fg=SUBTEXT,
            bg=BG
        )
        subtitle.pack(pady=(0, 60), anchor="center")

        self.toggle_button = ToggleButton(self, command=self.toggle, size=150)
        self.toggle_button.pack(pady=30, anchor="center")

        self._title_label = title
        self._subtitle_label = subtitle

    def on_resize(self, width, height):
        base_w, base_h = 720, 550
        scale = min(max(width / base_w, 0.5), 2.5)

        new_toggle = max(80, int(150 * scale))
        if hasattr(self, "toggle_button"):
            self.toggle_button.resize(new_toggle)

        new_title = max(12, int(28 * scale))
        new_sub = max(8, int(11 * scale))
        new_btn = max(8, int(13 * scale))

        try:
            self.title_font.configure(size=new_title)
            self.subtitle_font.configure(size=new_sub)
            self.btn_font.configure(size=new_btn)
            self.btn_test.config(font=self.btn_font)
        except Exception:
            pass

    def toggle(self, state):
        if state:
            Thread(target=speak, args=('Gesture control activated.',), daemon=True).start()
            time.sleep(1)
            Thread(target=speak, args=('Alright, let we ready your hand to control mouse.',), daemon=True).start()
            time.sleep(1)
            self.start_gesture_control()
        else:
            self.stop_gesture_control()
            Thread(target=speak, args=('Gesture control deactivated',), daemon=True).start()

    def start_gesture_control(self):
        if self.app.gesture_thread and self.app.gesture_thread.is_alive():
            return
            
        def gesture_worker():
            self.app.gesture_controller = FingerMouseController()
            self.app.gesture_controller.start_control()
            
        self.app.gesture_thread = Thread(target=gesture_worker, daemon=True)
        self.app.gesture_thread.start()

    def stop_gesture_control(self):
        if self.app.gesture_controller:
            self.app.gesture_controller.stop_control()
            self.app.gesture_controller = None
            self.app.gesture_thread = None

    def open_test_window(self):
        if self.app.test_window is not None and self.app.test_window.winfo_exists():
            self.app.test_window.lift()
            self.app.test_window.focus()
            return
        
        test_win = Toplevel(self)
        test_win.title("📷 Camera Test Window")
        test_win.geometry("500x400")
        test_win.configure(bg=TEST_WIN_BG)
        test_win.resizable(False, False)
        
        def on_closing():
            self.app.test_window = None
            test_win.destroy()
        
        test_win.protocol("WM_DELETE_WINDOW", on_closing)
        self.app.test_window = test_win
        
        test_label = tk.Label(
            test_win,
            text="📷 Camera Feed",
            font=("Segoe UI", 16, "bold"),
            bg=TEST_WIN_BG,
            fg=ACCENT
        )
        test_label.pack(pady=20)
        
        camera_frame = tk.Frame(test_win, bg=CAM_FRAME_BG, relief="solid", bd=1)
        camera_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        camera_placeholder = tk.Label(
            camera_frame,
            text="Camera Feed Display Area",
            font=("Segoe UI", 11),
            bg=CAM_FRAME_BG,
            fg=SUBTEXT
        )
        camera_placeholder.pack(expand=True)
        
        close_btn = tk.Button(
            test_win,
            text="✕ Close",
            font=("Segoe UI", 10, "bold"),
            bg=CLOSE_BTN_BG,
            fg=WHITE,
            bd=0,
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
            command=on_closing
        )
        close_btn.pack(pady=15)

class ToggleButton(tk.Frame):
    def __init__(self, parent, command=None, size=150):
        super().__init__(parent, bg=BG)
        self.command = command
        self.state = True
        self.size = size

        self.label_font = tkfont.Font(family="Segoe UI", size=max(10, int(self.size * 0.13)), weight="bold")

        self.canvas = tk.Canvas(self, width=self.size, height=self.size, highlightthickness=0, bd=0, bg=BG)
        self.canvas.pack()

        pad = int(self.size * 0.1)
        self.circle = self.canvas.create_oval(pad, pad, self.size - pad, self.size - pad, fill=TOGGLE_ON, outline="")
        glow_pad = max(3, int(self.size * 0.07))
        self.glow = self.canvas.create_oval(pad - glow_pad, pad - glow_pad, self.size - pad + glow_pad, self.size - pad + glow_pad, outline=TOGGLE_ON, width=max(1, int(self.size * 0.02)))
        self.label = self.canvas.create_text(self.size // 2, self.size // 2, text="ON", fill=WHITE, font=self.label_font)

        self.canvas.bind("<Button-1>", self.toggle)
        self.canvas.bind("<Enter>", self.on_hover)
        self.canvas.bind("<Leave>", self.on_leave)

    def resize(self, size):
        self.size = size
        self.canvas.config(width=size, height=size)
        pad = int(size * 0.1)
        glow_pad = max(3, int(size * 0.07))
        self.canvas.coords(self.circle, pad, pad, size - pad, size - pad)
        self.canvas.coords(self.glow, pad - glow_pad, pad - glow_pad, size - pad + glow_pad, size - pad + glow_pad)
        try:
            self.canvas.itemconfig(self.glow, width=max(1, int(size * 0.02)))
        except Exception:
            pass
        new_font_size = max(10, int(size * 0.13))
        try:
            self.label_font.configure(size=new_font_size)
            self.canvas.itemconfig(self.label, font=self.label_font)
        except Exception:
            self.canvas.itemconfig(self.label, font=("Segoe UI", new_font_size, "bold"))
        self.canvas.coords(self.label, size // 2, size // 2)

    def on_hover(self, event):
        self.canvas.config(cursor="hand2")

    def on_leave(self, event):
        self.canvas.config(cursor="arrow")

    def toggle(self, event=None):
        self.state = not self.state

        if self.state:
            self.canvas.itemconfig(self.circle, fill=TOGGLE_ON)
            self.canvas.itemconfig(self.glow, outline=TOGGLE_ON)
            self.canvas.itemconfig(self.label, text="ON")
        else:
            self.canvas.itemconfig(self.circle, fill=TOGGLE_OFF)
            self.canvas.itemconfig(self.glow, outline=TOGGLE_OFF)
            self.canvas.itemconfig(self.label, text="OFF")

        if self.command:
            self.command(self.state)

class AboutPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)

        title = tk.Label(
            self,
            text="👋 About Us",
            font=("Segoe UI", 26, "bold"),
            fg=ACCENT,
            bg=BG
        )
        title.pack(pady=40)

        description = tk.Label(
            self,
            text="Gesture Control Application\nControl your device with intuitive hand gestures",
            font=("Segoe UI", 12),
            fg=SUBTEXT,
            bg=BG,
            justify="center"
        )
        description.pack(pady=20)

        features = [
            "✓ Real-time gesture recognition",
            "✓ Multi-gesture support",
            "✓ Low-latency response",
            "✓ Modern & intuitive UI"
        ]

        for feature in features:
            feature_label = tk.Label(
                self,
                text=feature,
                font=("Segoe UI", 11),
                fg=ACCENT,
                bg=BG
            )
            feature_label.pack(pady=5)

if __name__ == "__main__":
    app = App()
    app.mainloop()
