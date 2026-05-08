"""
Crowd Intelligence System - Simple Modern GUI
Clean, working interface with real-time monitoring
"""

import cv2
import customtkinter as ctk
from PIL import Image, ImageTk
import threading
import time
from datetime import datetime
import json
from pathlib import Path
import numpy as np

# Import system modules
from modules.video_source import VideoSource
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.weapon_detector import WeaponDetector
from modules.alert_manager import CrowdAlertManager, WeaponAlertManager

# Set appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SimpleCrowdGUI(ctk.CTk):
    """Simple Modern GUI for Crowd Intelligence System"""
    
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("Crowd Intelligence System")
        self.geometry("1400x850")
        
        # Load configuration
        self.config = self.load_config()
        
        # System components
        self.video_source = None
        self.person_detector = None
        self.weapon_detector = None
        self.crowd_analyzer = None
        self.crowd_alert_manager = None
        self.weapon_alert_manager = None
        
        # State
        self.running = False
        self.paused = False
        self.current_frame = None
        self.display_frame = None
        self.show_detections = True
        self.show_weapons = True
        
        # Statistics
        self.stats = {
            'total_detections': 0,
            'current_count': 0,
            'max_count': 0,
            'weapon_alerts': 0,
            'crowd_alerts': 0,
            'fps': 0
        }
        
        # Create UI
        self.create_ui()
        
        # Bind close event
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def load_config(self):
        """Load configuration"""
        config_path = Path("config.json")
        if config_path.exists():
            with open(config_path) as f:
                return json.load(f)
        return {}
    
    def create_ui(self):
        """Create the UI"""
        
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Left sidebar
        self.create_sidebar()
        
        # Main content area
        self.create_main_area()
        
        # Right panel
        self.create_right_panel()
        
    def create_sidebar(self):
        """Create left sidebar with controls"""
        
        sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        
        # Title
        ctk.CTkLabel(
            sidebar,
            text="Crowd Intel",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(padx=20, pady=(30, 5))
        
        ctk.CTkLabel(
            sidebar,
            text="AI Surveillance",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(padx=20, pady=(0, 30))
        
        # Control buttons
        self.start_btn = ctk.CTkButton(
            sidebar,
            text="▶ Start System",
            command=self.start_system,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="green",
            hover_color="darkgreen"
        )
        self.start_btn.pack(padx=20, pady=10, fill="x")
        
        self.pause_btn = ctk.CTkButton(
            sidebar,
            text="⏸ Pause",
            command=self.toggle_pause,
            height=40,
            state="disabled"
        )
        self.pause_btn.pack(padx=20, pady=10, fill="x")
        
        self.stop_btn = ctk.CTkButton(
            sidebar,
            text="⏹ Stop",
            command=self.stop_system,
            height=40,
            state="disabled",
            fg_color="red",
            hover_color="darkred"
        )
        self.stop_btn.pack(padx=20, pady=10, fill="x")
        
        # Separator
        ctk.CTkFrame(sidebar, height=2, fg_color="gray30").pack(padx=20, pady=20, fill="x")
        
        # Detection toggles
        ctk.CTkLabel(
            sidebar,
            text="Detection Options",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(padx=20, pady=(10, 10))
        
        self.person_toggle = ctk.CTkSwitch(
            sidebar,
            text="Person Detection",
            command=self.toggle_person_detection
        )
        self.person_toggle.pack(padx=20, pady=8, anchor="w")
        self.person_toggle.select()
        
        self.weapon_toggle = ctk.CTkSwitch(
            sidebar,
            text="Weapon Detection",
            command=self.toggle_weapon_detection
        )
        self.weapon_toggle.pack(padx=20, pady=8, anchor="w")
        self.weapon_toggle.select()
        
        # Separator
        ctk.CTkFrame(sidebar, height=2, fg_color="gray30").pack(padx=20, pady=20, fill="x")
        
        # Screenshot button
        self.screenshot_btn = ctk.CTkButton(
            sidebar,
            text="📷 Screenshot",
            command=self.take_screenshot,
            state="disabled"
        )
        self.screenshot_btn.pack(padx=20, pady=10, fill="x")
        
    def create_main_area(self):
        """Create main video display area"""
        
        main_frame = ctk.CTkFrame(self)
        main_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkFrame(main_frame, height=60)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        header.grid_columnconfigure(0, weight=1)
        
        self.status_label = ctk.CTkLabel(
            header,
            text="● System Ready",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="gray"
        )
        self.status_label.pack(side="left", padx=20, pady=15)
        
        self.fps_label = ctk.CTkLabel(
            header,
            text="FPS: 0",
            font=ctk.CTkFont(size=14)
        )
        self.fps_label.pack(side="right", padx=20, pady=15)
        
        # Video display
        video_frame = ctk.CTkFrame(main_frame, fg_color="black")
        video_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        self.video_label = ctk.CTkLabel(
            video_frame,
            text="Click 'Start System' to begin",
            font=ctk.CTkFont(size=18),
            text_color="gray"
        )
        self.video_label.pack(expand=True, fill="both", padx=10, pady=10)
        
    def create_right_panel(self):
        """Create right statistics panel"""
        
        right_panel = ctk.CTkFrame(self, width=280)
        right_panel.grid(row=0, column=2, padx=(0, 10), pady=10, sticky="nsew")
        right_panel.grid_propagate(False)
        
        # Statistics title
        ctk.CTkLabel(
            right_panel,
            text="Live Statistics",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(padx=20, pady=(20, 15))
        
        # Current count (large display)
        count_frame = ctk.CTkFrame(right_panel, fg_color="gray20")
        count_frame.pack(padx=20, pady=10, fill="x")
        
        ctk.CTkLabel(
            count_frame,
            text="Current Count",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(pady=(15, 5))
        
        self.count_label = ctk.CTkLabel(
            count_frame,
            text="0",
            font=ctk.CTkFont(size=48, weight="bold"),
            text_color="cyan"
        )
        self.count_label.pack(pady=(5, 15))
        
        # Statistics cards
        self.create_stat_card(right_panel, "Total Detections", "total")
        self.create_stat_card(right_panel, "Peak Count", "peak")
        self.create_stat_card(right_panel, "Crowd Alerts", "crowd", "orange")
        self.create_stat_card(right_panel, "Weapon Alerts", "weapon", "red")
        
        # Alert log
        ctk.CTkLabel(
            right_panel,
            text="Recent Alerts",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(padx=20, pady=(20, 10))
        
        self.alert_text = ctk.CTkTextbox(right_panel, height=200, state="disabled")
        self.alert_text.pack(padx=20, pady=10, fill="both", expand=True)
        
    def create_stat_card(self, parent, title, key, color="white"):
        """Create a statistics card"""
        
        card = ctk.CTkFrame(parent, fg_color="gray25")
        card.pack(padx=20, pady=5, fill="x")
        
        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack(side="left", padx=15, pady=12)
        
        label = ctk.CTkLabel(
            card,
            text="0",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=color
        )
        label.pack(side="right", padx=15, pady=12)
        
        # Store reference
        setattr(self, f"{key}_stat_label", label)
        
    def start_system(self):
        """Start the surveillance system"""
        
        if self.running:
            return
        
        try:
            self.update_status("● Initializing...", "yellow")
            self.add_alert("Initializing system...", "yellow")
            
            # Initialize components
            camera_id = 0
            resolution = (320, 240)
            
            self.video_source = VideoSource(camera_id, resolution)
            if not self.video_source.start():
                raise Exception("Failed to start camera")
            
            model_path = self.config.get('detection', {}).get('model', 'yolov8n.pt')
            confidence = self.config.get('detection', {}).get('confidence_threshold', 0.5)
            use_gpu = self.config.get('detection', {}).get('use_gpu', False)
            
            self.person_detector = PersonDetector(model_path, confidence, use_gpu)
            self.person_detector.load_model()
            
            self.weapon_detector = WeaponDetector(model_path, confidence, use_gpu)
            self.weapon_detector.load_model()
            
            limits = self.config.get('alerts', {}).get('crowd_limits', {})
            self.crowd_analyzer = CrowdAnalyzer(
                safe_limit=limits.get('safe', 5),
                warning_limit=limits.get('warning', 10)
            )
            
            self.crowd_alert_manager = CrowdAlertManager()
            self.weapon_alert_manager = WeaponAlertManager()
            
            self.running = True
            self.paused = False
            
            # Update UI
            self.start_btn.configure(state="disabled")
            self.pause_btn.configure(state="normal")
            self.stop_btn.configure(state="normal")
            self.screenshot_btn.configure(state="normal")
            
            self.update_status("● System Running", "green")
            self.add_alert("System started successfully", "green")
            
            # Start processing thread
            threading.Thread(target=self.process_loop, daemon=True).start()
            
            # Start display update
            self.update_display()
            
        except Exception as e:
            self.update_status("● Error", "red")
            self.add_alert(f"Error: {str(e)}", "red")
            print(f"Error starting system: {e}")
            
    def stop_system(self):
        """Stop the surveillance system"""
        
        self.running = False
        self.paused = False
        
        if self.video_source:
            self.video_source.stop()
        
        # Update UI
        self.start_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled")
        self.stop_btn.configure(state="disabled")
        self.screenshot_btn.configure(state="disabled")
        
        self.update_status("● System Stopped", "gray")
        self.add_alert("System stopped", "gray")
        
    def toggle_pause(self):
        """Toggle pause state"""
        
        self.paused = not self.paused
        
        if self.paused:
            self.pause_btn.configure(text="▶ Resume")
            self.update_status("● Paused", "orange")
        else:
            self.pause_btn.configure(text="⏸ Pause")
            self.update_status("● System Running", "green")
            
    def process_loop(self):
        """Main processing loop"""
        
        fps_counter = 0
        fps_start = time.time()
        
        while self.running:
            if self.paused:
                time.sleep(0.1)
                continue
            
            try:
                ret, frame = self.video_source.read()
                if not ret or frame is None:
                    time.sleep(0.01)
                    continue
                
                display_frame = frame.copy()
                person_count = 0
                
                # Person detection
                if self.show_detections and self.person_detector:
                    detections, annotated = self.person_detector.detect(frame, return_annotated=True)
                    if annotated is not None:
                        display_frame = annotated
                    person_count = len(detections)
                    
                    # Update statistics
                    self.stats['current_count'] = person_count
                    self.stats['total_detections'] += person_count
                    self.stats['max_count'] = max(self.stats['max_count'], person_count)
                    
                    # Crowd analysis
                    if detections:
                        status = self.crowd_analyzer.analyze(detections)
                        if status['level'] in [1, 2]:
                            alert = self.crowd_alert_manager.check_alert(
                                person_count, 
                                'warning' if status['level'] == 1 else 'critical'
                            )
                            if alert:
                                self.stats['crowd_alerts'] += 1
                                self.add_alert(f"Crowd Alert: {person_count} people", "orange")
                
                # Weapon detection
                if self.show_weapons and self.weapon_detector:
                    weapon_detections, _ = self.weapon_detector.detect(frame, return_annotated=False)
                    if weapon_detections:
                        self.stats['weapon_alerts'] += 1
                        self.add_alert(f"⚠ WEAPON DETECTED!", "red")
                
                # Store frame for display
                self.display_frame = display_frame
                
                # Calculate FPS
                fps_counter += 1
                if time.time() - fps_start >= 1.0:
                    self.stats['fps'] = fps_counter
                    fps_counter = 0
                    fps_start = time.time()
                
                time.sleep(0.01)
                
            except Exception as e:
                print(f"Error in process loop: {e}")
                time.sleep(0.1)
                
    def update_display(self):
        """Update video display (called periodically)"""
        
        if not self.running:
            return
        
        try:
            if self.display_frame is not None:
                # Resize for display (2x)
                frame = cv2.resize(self.display_frame, (640, 480))
                
                # Convert to PhotoImage
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(image=img)
                
                self.video_label.configure(image=photo, text="")
                self.video_label.image = photo
            
            # Update statistics
            self.count_label.configure(text=str(self.stats['current_count']))
            self.total_stat_label.configure(text=str(self.stats['total_detections']))
            self.peak_stat_label.configure(text=str(self.stats['max_count']))
            self.crowd_stat_label.configure(text=str(self.stats['crowd_alerts']))
            self.weapon_stat_label.configure(text=str(self.stats['weapon_alerts']))
            self.fps_label.configure(text=f"FPS: {self.stats['fps']}")
            
        except Exception as e:
            print(f"Error updating display: {e}")
        
        # Schedule next update
        if self.running:
            self.after(33, self.update_display)  # ~30 FPS
        
    def update_status(self, text, color):
        """Update status label"""
        self.status_label.configure(text=text, text_color=color)
        
    def add_alert(self, message, color="white"):
        """Add alert to log"""
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        alert_msg = f"[{timestamp}] {message}\n"
        
        self.alert_text.configure(state="normal")
        self.alert_text.insert("1.0", alert_msg)
        
        # Keep only last 50 lines
        lines = self.alert_text.get("1.0", "end").split("\n")
        if len(lines) > 50:
            self.alert_text.delete("51.0", "end")
        
        self.alert_text.configure(state="disabled")
        
    def toggle_person_detection(self):
        """Toggle person detection"""
        self.show_detections = self.person_toggle.get()
        
    def toggle_weapon_detection(self):
        """Toggle weapon detection"""
        self.show_weapons = self.weapon_toggle.get()
        
    def take_screenshot(self):
        """Take a screenshot"""
        
        if self.display_frame is None:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshots/screenshot_{timestamp}.jpg"
        
        Path("screenshots").mkdir(exist_ok=True)
        cv2.imwrite(filename, self.display_frame)
        
        self.add_alert(f"Screenshot saved: {filename}", "cyan")
        
    def on_closing(self):
        """Handle window close"""
        
        self.stop_system()
        time.sleep(0.5)
        self.destroy()


def main():
    """Main entry point"""
    
    print("=" * 70)
    print("CROWD INTELLIGENCE SYSTEM - MODERN GUI")
    print("=" * 70)
    
    app = SimpleCrowdGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
