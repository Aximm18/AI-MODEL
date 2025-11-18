import tkinter as tk
from tkinter import ttk
import cv2
import mediapipe as mp
import pyautogui
import math
import os
import warnings
from PIL import Image, ImageTk
import threading
import time

warnings.filterwarnings("ignore")
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

class FingerMouseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Finger Mouse Controller")
        self.root.geometry("800x650")
        
        self.is_running = False
        self.cap = None
        self.hands = None
        self.last_click_time = 0
        self.click_cooldown = 0.8
        self.last_click_pos = None
        self.double_click_threshold = 0.03  # Distance threshold for double click
        self.double_click_time = 0.5  # Time threshold for double click (seconds)
        
        self.smooth_x, self.smooth_y = pyautogui.position()
        
        self.setup_mediapipe()
        self.create_gui()
        
    def setup_mediapipe(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
            model_complexity=0
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.screen_width, self.screen_height = pyautogui.size()
        
    def create_gui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="🎯 Finger Mouse Controller", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=10)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        self.start_button = ttk.Button(button_frame, text="🚀 Start Control", 
                                      command=self.start_control, width=15)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="🛑 Stop Control", 
                                     command=self.stop_control, state='disabled', width=15)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        camera_frame = ttk.Frame(main_frame)
        camera_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        self.camera_label = tk.Label(camera_frame, bg='black', width=80, height=20)
        self.camera_label.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
        
        instructions_text = """• Move INDEX FINGER to control cursor
• Touch THUMB & INDEX to CLICK  
• Quick double touch for DOUBLE CLICK
• Keep hand visible in camera
• Good lighting improves detection"""
        
        instructions_label = ttk.Label(main_frame, text=instructions_text, 
                                     justify=tk.LEFT, font=('Arial', 10))
        instructions_label.pack(pady=5)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Click Start Control")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, 
                              relief='sunken', padding=3)
        status_bar.pack(fill=tk.X, pady=5)
        
    def calculate_distance(self, point1, point2):
        return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)
    
    def start_control(self):
        self.is_running = True
        self.start_button.config(state='disabled')
        self.stop_button.config(state='normal')
        self.status_var.set("Starting camera...")
        
        self.control_thread = threading.Thread(target=self.control_mouse)
        self.control_thread.daemon = True
        self.control_thread.start()
        
    def stop_control(self):
        self.is_running = False
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
        self.status_var.set("Stopped")
        
        if self.cap and self.cap.isOpened():
            self.cap.release()
        cv2.destroyAllWindows()
        
    def control_mouse(self):
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            self.status_var.set("❌ Cannot open camera!")
            self.is_running = False
            self.root.after(0, self.enable_start_button)
            return
            
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        self.cap.set(cv2.CAP_PROP_FPS, 15)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        self.status_var.set("✅ Camera active - Show your hand")
        
        frame_skip = 2
        frame_count = 0
        
        # Double click variables
        click_count = 0
        first_click_time = 0
        double_click_interval = 0.5  # 500ms for double click
        last_gesture_time = 0
        gesture_cooldown = 0.3
        
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                continue
                
            frame_count += 1
            if frame_count % frame_skip != 0:
                continue
                
            frame = cv2.flip(frame, 1)
            
            hand_detected = False
            click_detected = False
            double_click_detected = False
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)
            
            if results.multi_hand_landmarks:
                hand_detected = True
                for hand_landmarks in results.multi_hand_landmarks:
                    index_tip = hand_landmarks.landmark[8]
                    thumb_tip = hand_landmarks.landmark[4]
                    
                    x = int(index_tip.x * self.screen_width)
                    y = int(index_tip.y * self.screen_height)
                    
                    self.smooth_x = int(self.smooth_x * 0.7 + x * 0.3)
                    self.smooth_y = int(self.smooth_y * 0.7 + y * 0.3)
                    
                    pyautogui.moveTo(self.smooth_x, self.smooth_y)
                    
                    distance = self.calculate_distance(index_tip, thumb_tip)
                    current_time = time.time()
                    
                    # Click detection with improved double click logic
                    if distance < 0.05 and (current_time - last_gesture_time) > gesture_cooldown:
                        last_gesture_time = current_time
                        
                        # Check if this is a double click
                        if current_time - first_click_time < double_click_interval and click_count == 1:
                            # Double click detected
                            pyautogui.doubleClick()
                            double_click_detected = True
                            click_count = 0
                            first_click_time = 0
                        else:
                            # Single click detected
                            pyautogui.click()
                            click_detected = True
                            click_count = 1
                            first_click_time = current_time
                    
                    # Reset click count if too much time passed for double click
                    if current_time - first_click_time > double_click_interval and click_count == 1:
                        click_count = 0
                        first_click_time = 0
                
            if hand_detected:
                status = "✅ Hand tracking"
                if click_detected:
                    status += " + CLICK"
                if double_click_detected:
                    status += " + DOUBLE CLICK"
            else:
                status = "❌ Show hand to camera"
                
            self.root.after(0, self.update_status, status)
            self.root.after(0, self.update_camera, frame)
        
        if self.cap and self.cap.isOpened():
            self.cap.release()
    
    def calculate_distance_points(self, point1, point2):
        """Calculate distance between two points (x,y tuples)"""
        if point1 is None or point2 is None:
            return float('inf')
        return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
        
    def update_status(self, status):
        self.status_var.set(status)
        
    def update_camera(self, frame):
        display_frame = cv2.resize(frame, (640, 480))
        display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(display_frame)
        imgtk = ImageTk.PhotoImage(image=img)
        self.camera_label.configure(image=imgtk)
        self.camera_label.image = imgtk
        
    def enable_start_button(self):
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
        
    def on_closing(self):
        self.stop_control()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = FingerMouseApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()