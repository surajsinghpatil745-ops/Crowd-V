"""
Crowd Intelligence System - Modern GUI Edition
A sleek, modern interface with real-time monitoring
"""

import cv2
import customtkinter as ctk
from PIL import Image, ImageTk
import threading
import time
from datetime import datetime
import json
from pathlib import Path
from typing import Optional
import numpy as np

# Import system modules
from modules.video_source import VideoSource
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.weapon_detector import WeaponDetector
from modules.alert_manager import CrowdAlertManager, WeaponAlertManager

# Set appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ModernGUI(ctk.CTk):
    """Modern GUI for Crowd Intelligence System"""
    
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("Crowd Intelligence System")
        self.geometry("1400x900")
        
        # Load configuration
        self.config = self.load_config()
        
        # System components
        self.video_source: Optional[VideoSource] = None
        self.person_detector: Optional[PersonDetector] = None
        self.weapon_detector: Optional[WeaponDetector] = None
        self.crowd_analyzer: Optional[CrowdAnalyzer] = None
        self.crowd_alert_manager: Optional[CrowdAlertManager] = None
        self.weapon_alert_manager: Optional[WeaponAlertManager] = None
        
        # State
        self.running = False
        self.paused = False
        self.current_frame = None
        self.display_scale = 1.0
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
        """Create the modern UI"""
        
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
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        sidebar.grid_rowconfigure(10, weight=1)
        
        # Logo/Title
        title = ctk.CTkLabel(
            sidebar,
            text="Crowd Intel",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        subtitle = ctk.CTkLabel(
            sidebar,
            text="AI Surveillance System",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        subtitle.grid(row=1, column=0, padx=20, pady=(0, 20))
        
        # Control buttons
        self.start_btn = ctk.CTkButton(
            sidebar,
            text="▶ Start System",
            command=self.start_system,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="green",
            hover_color="darkgreen"
        )
        self.start_btn.grid(row=2, column=0, padx=20, pady=10)
        
        self.pause_btn = ctk.CTkButton(
            sidebar,
            text="⏸ Pause",
            command=self.toggle_pause,
            height=40,
            state="disabled"
        )
        self.pause_btn.grid(row=3, column=0, padx=20, pady=10)
        
        self.stop_btn = ctk.CTkButton(
            sidebar,
            text="⏹ Stop",
            command=self.stop_system,
            height=40,
            state="disabled",
            fg_color="red",
            hover_color="darkred"
        )
        self.stop_btn.grid(row=4, column=0, padx=20, pady=10)
        
        # Separator
        separator = ctk.CTkFrame(sidebar, height=2, fg_color="gray30")
        separator.grid(row=5, column=0, padx=20, pady=20, sticky="ew")
        
        # Detection toggles
        ctk.CTkLabel(
            sidebar,
            text="Detection Options",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=6, column=0, padx=20, pady=(10, 5))
        
        self.person_toggle = ctk.CTkSwitch(
            sidebar,
            text="Person Detection",
            command=self.toggle_person_detection
        )
        self.person_toggle.grid(row=7, column=0, padx=20, pady=5, sticky="w")
        self.person_toggle.select()
        
        self.weapon_toggle = ctk.CTkSwitch(
            sidebar,
            text="Weapon Detection",
            command=self.toggle_weapon_detection
        )
        self.weapon_toggle.grid(row=8, column=0, padx=20, pady=5, sticky="w")
        self.weapon_toggle.select()
        
        # Separator
        separator2 = ctk.CTkFrame(sidebar, height=2, fg_color="gray30")
        separator2.grid(row=9, column=0, padx=20, pady=20, sticky="ew")
        
        # Screenshot button
        self.screenshot_btn = ctk.CTkButton(
            sidebar,
            text="📷 Screenshot",
            command=self.take_screenshot,
            state="disabled"
        )
        self.screenshot_btn.grid(row=11, column=0, padx=20, pady=10)
        
        # Settings button
        settings_btn = ctk.CTkButton(
            sidebar,
            text="⚙ Settings",
            command=self.show_settings
        )
        settings_btn.grid(row=12, column=0, padx=20, pady=10)
        
    def create_main_area(self):
        """Create main video display area"""
        
        main_frame = ctk.CTkFrame(self)
        main_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkFrame(main_frame, height=60)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        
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
        video_frame = ctk.CTkFrame(main_frame)
        video_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        self.video_label = ctk.CTkLabel(video_frame, text="")
        self.video_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Control bar
        control_bar = ctk.CTkFrame(main_frame, height=50)
        control_bar.grid(row=2, column=0, sticky="ew", padx=10, pady=(5, 10))
        
        ctk.CTkLabel(
            control_bar,
            text="Display Scale:",
            font=ctk.CTkFont(size=12)
        ).pack(side="left", padx=(20, 10), pady=10)
        
        self.scale_slider = ctk.CTkSlider(
            control_bar,
            from_=0.5,
            to=2.0,
            number_of_steps=15,
            command=self.update_scale
        )
        self.scale_slider.set(1.0)
        self.scale_slider.pack(side="left", padx=10, pady=10, fill="x", expand=True)
        
        self.scale_value = ctk.CTkLabel(
            control_bar,
            text="1.0x",
            font=ctk.CTkFont(size=12)
        )
        self.scale_value.pack(side="left", padx=(10, 20), pady=10)
        
    def create_right_panel(self):
        """Create right statistics panel"""
        
        right_panel = ctk.CTkFrame(self, width=300)
        right_panel.grid(row=0, column=2, padx=(0, 10), pady=10, sticky="nsew")
        right_panel.grid_propagate(False)
        
        # Statistics title
        ctk.CTkLabel(
            right_panel,
            text="Live Statistics",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(padx=20, pady=(20, 10))
        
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
        self.create_stat_card(right_panel, "Total Detections", "total_detections")
        self.create_stat_card(right_panel, "Peak Count", "max_count")
        self.create_stat_card(right_panel, "Crowd Alerts", "crowd_alerts", "orange")
        self.create_stat_card(right_panel, "Weapon Alerts", "weapon_alerts", "red")
        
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
        ).pack(side="left", padx=15, pady=10)
        
        label = ctk.CTkLabel(
            card,
            text="0",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=color
        )
        label.pack(side="right", padx=15, pady=10)
        
        # Store reference
        setattr(self, f"{key}_label", label)
        
    def start_system(self):
        """Start the surveillance system"""
        
        if self.running:
            return
        
        try:
            self.update_status("● Initializing...", "yellow")
            
            # Initialize components
            camera_id = self.config.get('cameras', {}).get('default_camera', 0)
            resolution = tuple(self.config.get('cameras', {}).get('default_resolution', [320, 240]))
            
            self.video_source = VideoSource(camera_id, resolution)
            
            model_path = self.config.get('detection', {}).get('model', 'yolov8n.pt')
            confidence = self.config.get('detection', {}).get('confidence_threshold', 0.5)
            use_gpu = self.config.get('detection', {}).get('use_gpu', False)
            
            self.person_detector = PersonDetector(model_path, confidence, use_gpu)
            self.weapon_detector = WeaponDetector(model_path, confidence, use_gpu)
            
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
            
            # Start processing thread
            threading.Thread(target=self.process_loop, daemon=True).start()
            
            self.add_alert("System started successfully", "green")
            
        except Exception as e:
            self.update_status("● Error", "red")
            self.add_alert(f"Error: {str(e)}", "red")
            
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
            
            frame = self.video_source.read()
            if frame is None:
                continue
            
            # Person detection
            person_count = 0
            detections = []
            if self.show_detections:
                detections, annotated = self.person_detector.detect(frame, return_annotated=True)
                if annotated is not None:
                    frame = annotated
                person_count = len(detections)
                
                # Update statistics
                self.stats['current_count'] = person_count
                self.stats['total_detections'] += person_count
                self.stats['max_count'] = max(self.stats['max_count'], person_count)
                
                # Crowd analysis
                status = self.crowd_analyzer.analyze(detections)
                if status['level'] in [1, 2]:  # warning or critical
                    alert = self.crowd_alert_manager.check_alert(person_count, 'warning' if status['level'] == 1 else 'critical')
                    if alert:
                        self.stats['crowd_alerts'] += 1
                        self.add_alert(f"Crowd Alert: {person_count} people detected", "orange")
            
            # Weapon detection
            if self.show_weapons:
                weapon_detections, _ = self.weapon_detector.detect(frame, return_annotated=False)
                if weapon_detections:
                    self.stats['weapon_alerts'] += 1
                    danger = max([d.get('danger_level', 1) for d in weapon_detections])
                    self.add_alert(f"⚠ WEAPON DETECTED! Count: {len(weapon_detections)}", "red")
            
            # Add info overlay
            if person_count > 0:
                cv2.putText(frame, f"Count: {person_count}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            self.current_frame = frame
            
            # Update display
            self.after(0, self.update_video_display)
            
            # Calculate FPS
            fps_counter += 1
            if time.time() - fps_start >= 1.0:
                self.stats['fps'] = fps_counter
                fps_counter = 0
                fps_start = time.time()
                self.after(0, self.update_statistics)
            
            time.sleep(0.01)
            
    def update_video_display(self):
        """Update video display"""
        
        if self.current_frame is None:
            return
        
        frame = self.current_frame.copy()
        
        # Scale frame
        if self.display_scale != 1.0:
            new_width = int(frame.shape[1] * self.display_scale)
            new_height = int(frame.shape[0] * self.display_scale)
            frame = cv2.resize(frame, (new_width, new_height))
        
        # Convert to PhotoImage
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        photo = ImageTk.PhotoImage(image=img)
        
        self.video_label.configure(image=photo)
        self.video_label.image = photo
        
    def update_statistics(self):
        """Update statistics display"""
        
        self.count_label.configure(text=str(self.stats['current_count']))
        self.total_detections_label.configure(text=str(self.stats['total_detections']))
        self.max_count_label.configure(text=str(self.stats['max_count']))
        self.crowd_alerts_label.configure(text=str(self.stats['crowd_alerts']))
        self.weapon_alerts_label.configure(text=str(self.stats['weapon_alerts']))
        self.fps_label.configure(text=f"FPS: {self.stats['fps']}")
        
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
        
    def update_scale(self, value):
        """Update display scale"""
        self.display_scale = float(value)
        self.scale_value.configure(text=f"{value:.1f}x")
        
    def toggle_person_detection(self):
        """Toggle person detection"""
        self.show_detections = self.person_toggle.get()
        
    def toggle_weapon_detection(self):
        """Toggle weapon detection"""
        self.show_weapons = self.weapon_toggle.get()
        
    def take_screenshot(self):
        """Take a screenshot"""
        
        if self.current_frame is None:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshots/screenshot_{timestamp}.jpg"
        
        Path("screenshots").mkdir(exist_ok=True)
        cv2.imwrite(filename, self.current_frame)
        
        self.add_alert(f"Screenshot saved: {filename}", "cyan")
        
    def show_settings(self):
        """Show settings dialog"""
        
        dialog = ctk.CTkToplevel(self)
        dialog.title("Settings")
        dialog.geometry("400x300")
        
        ctk.CTkLabel(
            dialog,
            text="Settings",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=20)
        
        ctk.CTkLabel(dialog, text="Coming soon...").pack(pady=20)
        
    def on_closing(self):
        """Handle window close"""
        
        self.stop_system()
        self.destroy()


def main():
    """Main entry point"""
    
    print("=" * 70)
    print("CROWD INTELLIGENCE SYSTEM - MODERN GUI")
    print("=" * 70)
    
    app = ModernGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
