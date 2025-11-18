import cv2
import mediapipe as mp
import pyautogui
import math
import os
import warnings
import time
import threading

warnings.filterwarnings("ignore")
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

class FingerMouseController:
    def __init__(self):
        self.is_running = False
        self.cap = None
        self.hands = None
        
        # Click control variables
        self.last_click_time = 0
        self.click_cooldown = 0.5
        
        # Double click variables
        self.click_count = 0
        self.first_click_time = 0
        self.double_click_interval = 0.6
        self.last_gesture_time = 0
        self.gesture_cooldown = 0.4
        
        # Smooth cursor movement
        self.smooth_x, self.smooth_y = pyautogui.position()
        self.screen_width, self.screen_height = pyautogui.size()
        
        self.setup_mediapipe()
        
    def setup_mediapipe(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6,
            model_complexity=0
        )
        
    def calculate_distance(self, point1, point2):
        return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)
    
    def start_control(self):
        self.is_running = True
        print("🚀 Finger Mouse Controller Started")
        print("✅ Hand tracking active")
        print("• Move INDEX FINGER to control cursor")
        print("• Touch THUMB & INDEX to CLICK")
        print("• Quick double touch for DOUBLE CLICK")
        print("• Press Ctrl+C to stop\n")
        
        self.control_thread = threading.Thread(target=self.control_mouse)
        self.control_thread.daemon = True
        self.control_thread.start()
        
    def stop_control(self):
        self.is_running = False
        if self.cap and self.cap.isOpened():
            self.cap.release()
        cv2.destroyAllWindows()
        print("🛑 Finger Mouse Controller stopped")
        
    def control_mouse(self):
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            print("❌ Cannot open camera!")
            return
            
        # Optimized camera settings
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        self.cap.set(cv2.CAP_PROP_FPS, 20)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        frame_skip = 2
        frame_count = 0
        
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                continue
                
            frame_count += 1
            if frame_count % frame_skip != 0:
                continue
                
            frame = cv2.flip(frame, 1)
            
            # Process hand detection
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    index_tip = hand_landmarks.landmark[8]
                    thumb_tip = hand_landmarks.landmark[4]
                    
                    # Smooth cursor movement
                    x = int(index_tip.x * self.screen_width)
                    y = int(index_tip.y * self.screen_height)
                    
                    self.smooth_x = int(self.smooth_x * 0.7 + x * 0.3)
                    self.smooth_y = int(self.smooth_y * 0.7 + y * 0.3)
                    
                    pyautogui.moveTo(self.smooth_x, self.smooth_y)
                    
                    # Calculate distance between thumb and index finger
                    distance = self.calculate_distance(index_tip, thumb_tip)
                    current_time = time.time()
                    
                    # Click detection
                    if distance < 0.04:
                        if (current_time - self.last_gesture_time) > self.gesture_cooldown:
                            self.last_gesture_time = current_time
                            
                            # Check if this is a double click
                            if (current_time - self.first_click_time < self.double_click_interval and 
                                self.click_count == 1):
                                # Double click detected
                                pyautogui.doubleClick()
                                self.click_count = 0
                                self.first_click_time = 0
                                print("🖱️ Double click")
                            else:
                                # Single click detected
                                pyautogui.click()
                                self.click_count = 1
                                self.first_click_time = current_time
                                print("🖱️ Click")
                    
                    # Reset click count if too much time passed for double click
                    if (current_time - self.first_click_time > self.double_click_interval and 
                        self.click_count == 1):
                        self.click_count = 0
                        self.first_click_time = 0
        
        if self.cap and self.cap.isOpened():
            self.cap.release()

def main():
    controller = FingerMouseController()
    
    try:
        controller.start_control()
        print("Controller running in background...")
        
        # Keep the main thread alive
        while controller.is_running:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping controller...")
        controller.stop_control()
    except Exception as e:
        print(f"❌ Error: {e}")
        controller.stop_control()
