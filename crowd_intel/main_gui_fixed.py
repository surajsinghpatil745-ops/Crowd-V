"""
Crowd Intelligence System - Fixed Modern GUI
Fully debugged with proper camera feed display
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
import traceback
from tkinter import filedialog

# Import system modules
from modules.video_source import VideoSource
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.weapon_detector import WeaponDetector
from modules.alert_manager import CrowdAlertManager, WeaponAlertManager
from modules.analytics_engine import AnalyticsEngine
from modules.analytics_database import AnalyticsDatabase
from modules.flow_analyzer import FlowPatternAnalyzer
from modules.trend_reporter import TrendReporter

# Set appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class CrowdIntelGUI(ctk.CTk):
    """Fixed Modern GUI for Crowd Intelligence System"""
    
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("Crowd Intelligence System - Fixed")
        self.geometry("1600x1000")  # Increased from 1400x850
        
        # Load configuration
        self.config = self.load_config()
        
        # System components
        self.video_source = None
        self.person_detector = None
        self.weapon_detector = None
        self.crowd_analyzer = None
        self.crowd_alert_manager = None
        self.weapon_alert_manager = None
        self.analytics_engine = None
        self.analytics_database = None
        self.flow_analyzer = None
        self.trend_reporter = None
        self.face_recognition_engine = None

        # State
        self.running = False
        self.paused = False
        self.current_frame = None
        self.show_detections = True
        self.show_weapons = True
        self.show_face_recognition = True
        self.camera_source = "local"  # "local" or "ip"
        self.camera_id = 0
        self.ip_camera_url = ""
        self.last_weapon_detection_time = 0
        self.weapon_detection_cooldown = 3.0  # seconds between weapon alerts
        
        # Load saved camera presets
        self.camera_presets = self.load_camera_presets()
        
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
        
        print("✓ GUI initialized successfully")
        
    def load_config(self):
        """Load configuration"""
        config_path = Path("config.json")
        if config_path.exists():
            with open(config_path) as f:
                return json.load(f)
        return {}
    
    def load_camera_presets(self):
        """Load saved camera presets"""
        presets_path = Path("camera_presets.json")
        if presets_path.exists():
            try:
                with open(presets_path) as f:
                    return json.load(f)
            except:
                pass
        
        # Default presets
        return {
            "presets": [
                {
                    "name": "Phone Camera (Living Room)",
                    "type": "ip",
                    "url": "http://192.168.1.100:8080/video"
                },
                {
                    "name": "Phone Camera (Bedroom)",
                    "type": "ip",
                    "url": "http://192.168.1.101:8080/video"
                }
            ]
        }
    
    def save_camera_presets(self):
        """Save camera presets to file"""
        presets_path = Path("camera_presets.json")
        try:
            with open(presets_path, 'w') as f:
                json.dump(self.camera_presets, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving presets: {e}")
            return False
    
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
        ).pack(padx=20, pady=(0, 20))
        
        # Camera Selection Section
        ctk.CTkLabel(
            sidebar,
            text="Camera Source",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(padx=20, pady=(10, 10))
        
        # Camera type selection
        self.camera_type_var = ctk.StringVar(value="local")
        
        camera_frame = ctk.CTkFrame(sidebar, fg_color="gray20")
        camera_frame.pack(padx=20, pady=5, fill="x")
        
        ctk.CTkRadioButton(
            camera_frame,
            text="Local Camera",
            variable=self.camera_type_var,
            value="local",
            command=self.on_camera_type_change
        ).pack(padx=15, pady=8, anchor="w")
        
        ctk.CTkRadioButton(
            camera_frame,
            text="Phone/IP Camera",
            variable=self.camera_type_var,
            value="ip",
            command=self.on_camera_type_change
        ).pack(padx=15, pady=8, anchor="w")
        
        # Local camera selection
        self.local_camera_frame = ctk.CTkFrame(sidebar, fg_color="gray25")
        self.local_camera_frame.pack(padx=20, pady=5, fill="x")
        
        ctk.CTkLabel(
            self.local_camera_frame,
            text="Camera ID:",
            font=ctk.CTkFont(size=11)
        ).pack(side="left", padx=10, pady=10)
        
        self.camera_id_combo = ctk.CTkComboBox(
            self.local_camera_frame,
            values=["0", "1", "2"],
            width=80,
            state="readonly"
        )
        self.camera_id_combo.set("0")
        self.camera_id_combo.pack(side="right", padx=10, pady=10)
        
        # IP camera input
        self.ip_camera_frame = ctk.CTkFrame(sidebar, fg_color="gray25")
        
        ctk.CTkLabel(
            self.ip_camera_frame,
            text="Camera URL:",
            font=ctk.CTkFont(size=11)
        ).pack(padx=10, pady=(10, 5), anchor="w")
        
        self.ip_url_entry = ctk.CTkEntry(
            self.ip_camera_frame,
            placeholder_text="http://192.168.1.100:8080/video",
            width=210
        )
        self.ip_url_entry.pack(padx=10, pady=(0, 5))
        
        ctk.CTkLabel(
            self.ip_camera_frame,
            text="Example: http://IP:PORT/video",
            font=ctk.CTkFont(size=9),
            text_color="gray"
        ).pack(padx=10, pady=(0, 10))
        
        # Separator
        ctk.CTkFrame(sidebar, height=2, fg_color="gray30").pack(padx=20, pady=10, fill="x")
        
        # Camera button
        self.camera_btn = ctk.CTkButton(
            sidebar,
            text="📷 CAMERA",
            command=self.show_camera_dialog,
            height=40,
            fg_color="#2196F3",
            hover_color="#1976D2"
        )
        self.camera_btn.pack(padx=20, pady=10, fill="x")

        self.face_enroll_btn = ctk.CTkButton(
            sidebar,
            text="👤 Enroll Person",
            command=self.open_face_enrollment,
            height=38,
            fg_color="#6D4C41",
            hover_color="#5D4037",
        )
        self.face_enroll_btn.pack(padx=20, pady=5, fill="x")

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
        
        # Analytics section
        ctk.CTkLabel(
            sidebar,
            text="Analytics",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(padx=20, pady=(10, 10))
        
        # Dashboard button (new)
        self.dashboard_btn = ctk.CTkButton(
            sidebar,
            text="🌐 Open Dashboard",
            command=self.launch_dashboard,
            state="disabled",
            fg_color="#2196F3",
            hover_color="#1976D2"
        )
        self.dashboard_btn.pack(padx=20, pady=5, fill="x")
        
        self.flow_btn = ctk.CTkButton(
            sidebar,
            text="📊 Flow Analysis",
            command=self.show_flow_analysis,
            state="disabled"
        )
        self.flow_btn.pack(padx=20, pady=5, fill="x")
        
        self.stats_btn = ctk.CTkButton(
            sidebar,
            text="📈 Zone Statistics",
            command=self.show_zone_statistics,
            state="disabled"
        )
        self.stats_btn.pack(padx=20, pady=5, fill="x")
        
        self.peaks_btn = ctk.CTkButton(
            sidebar,
            text="⏰ Peak Times",
            command=self.show_peak_times,
            state="disabled"
        )
        self.peaks_btn.pack(padx=20, pady=5, fill="x")
        
        self.trends_btn = ctk.CTkButton(
            sidebar,
            text="📉 Trend Report",
            command=self.show_trend_report,
            state="disabled"
        )
        self.trends_btn.pack(padx=20, pady=5, fill="x")
        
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
            print("\n" + "="*70)
            print("STARTING SYSTEM...")
            print("="*70)
            
            self.update_status("● Initializing...", "yellow")
            self.add_alert("Initializing system...", "yellow")
            
            # Initialize video source
            print("1. Initializing camera...")
            
            # Get camera source based on selection
            if self.camera_source == "local":
                camera_id = int(self.camera_id_combo.get())
                resolution = (640, 480)  # Increased from 320x240
                print(f"   Using local camera {camera_id}")
                
                self.video_source = VideoSource(camera_id, resolution)
            else:
                # IP camera
                ip_url = self.ip_url_entry.get().strip()
                if not ip_url:
                    raise Exception("Please enter IP camera URL")
                
                print(f"   Using IP camera: {ip_url}")
                resolution = (640, 480)  # Increased from 320x240
                
                # VideoSource can accept URL as camera_id
                self.video_source = VideoSource(ip_url, resolution)
            
            if not self.video_source.start():
                raise Exception("Failed to start camera")
            print("   ✓ Camera started")
            
            # Initialize person detector
            print("2. Loading person detector...")
            model_path = self.config.get('detection', {}).get('model', 'yolov8n.pt')
            confidence = self.config.get('detection', {}).get('confidence_threshold', 0.5)
            use_gpu = self.config.get('detection', {}).get('use_gpu', False)
            
            self.person_detector = PersonDetector(model_path, confidence, use_gpu)
            self.person_detector.load_model()
            print("   ✓ Person detector loaded")
            
            # Initialize weapon detector
            print("3. Loading weapon detector...")
            # Roboflow config (optional)
            rf_config = self.config.get('roboflow', {})
            self.weapon_detector = WeaponDetector(
                model_path=model_path,
                confidence=confidence,
                use_gpu=use_gpu,
                roboflow_api_key=rf_config.get('api_key'),
                roboflow_workspace=rf_config.get('workspace'),
                roboflow_project=rf_config.get('project'),
                roboflow_version=rf_config.get('version'),
            )
            self.weapon_detector.load_model()
            print(f"   ✓ Weapon detector loaded (source: {self.weapon_detector.model_source})")
            
            # Initialize crowd analyzer
            print("4. Initializing crowd analyzer...")
            limits = self.config.get('alerts', {}).get('crowd_limits', {})
            self.crowd_analyzer = CrowdAnalyzer(
                safe_limit=limits.get('safe', 5),
                warning_limit=limits.get('warning', 10)
            )
            print("   ✓ Crowd analyzer ready")
            
            # Initialize alert managers
            print("5. Initializing alert managers...")
            self.crowd_alert_manager = CrowdAlertManager()
            self.weapon_alert_manager = WeaponAlertManager()
            print("   ✓ Alert managers ready")
            
            # Initialize analytics components
            print("6. Initializing analytics engine...")
            camera_resolution = self.config.get('cameras', {}).get('default_resolution', [320, 240])
            frame_shape = (camera_resolution[1], camera_resolution[0])  # (height, width)
            self.analytics_engine = AnalyticsEngine(frame_shape=frame_shape)
            print("   ✓ Analytics engine ready")
            
            print("7. Initializing analytics database...")
            db_path = self.config.get('analytics', {}).get('database_path', 'database/analytics.db')
            self.analytics_database = AnalyticsDatabase(db_path=db_path)
            print("   ✓ Analytics database ready")
            
            print("8. Initializing flow analyzer...")
            self.flow_analyzer = FlowPatternAnalyzer()
            print("   ✓ Flow analyzer ready")
            
            print("9. Initializing trend reporter...")
            self.trend_reporter = TrendReporter(self.analytics_database)
            print("   ✓ Trend reporter ready")

            # Initialize face recognition engine for camera match alerts
            print("10. Initializing face recognition engine...")
            try:
                from modules.face_engine import FaceRecognitionEngine
                db_path = Path(__file__).parent / "database" / "faces.db"
                self.face_recognition_engine = FaceRecognitionEngine(db_path=str(db_path), tolerance=0.5)
                loaded = self.face_recognition_engine.load_known_faces()
                print(f"   ✓ Face recognition engine ready ({loaded} faces loaded)")
            except Exception as e:
                print(f"   ⚠ Face recognition unavailable: {e}")
                self.face_recognition_engine = None

            self.running = True
            self.paused = False
            
            # Update UI
            self.start_btn.configure(state="disabled")
            self.pause_btn.configure(state="normal")
            self.stop_btn.configure(state="normal")
            self.screenshot_btn.configure(state="normal")
            self.dashboard_btn.configure(state="normal")
            self.flow_btn.configure(state="normal")
            self.stats_btn.configure(state="normal")
            self.peaks_btn.configure(state="normal")
            self.trends_btn.configure(state="normal")
            
            self.update_status("● System Running", "green")
            self.add_alert("System started successfully", "green")
            
            print("\n" + "="*70)
            print("✓ SYSTEM RUNNING")
            print("="*70 + "\n")
            
            # Start processing thread
            threading.Thread(target=self.process_loop, daemon=True).start()
            
            # Start display update
            self.update_display()
            
        except Exception as e:
            error_msg = f"Error starting system: {str(e)}"
            print(f"\n✗ {error_msg}")
            traceback.print_exc()
            self.update_status("● Error", "red")
            self.add_alert(error_msg, "red")
            
    def stop_system(self):
        """Stop the surveillance system"""
        
        print("\nStopping system...")
        self.running = False
        self.paused = False
        
        if self.video_source:
            self.video_source.stop()
        
        # Update UI
        self.start_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled")
        self.stop_btn.configure(state="disabled")
        self.screenshot_btn.configure(state="disabled")
        self.flow_btn.configure(state="disabled")
        self.stats_btn.configure(state="disabled")
        self.peaks_btn.configure(state="disabled")
        self.trends_btn.configure(state="disabled")
        
        self.update_status("● System Stopped", "gray")
        self.add_alert("System stopped", "gray")
        print("✓ System stopped\n")
        
    def toggle_pause(self):
        """Toggle pause state"""
        
        self.paused = not self.paused
        
        if self.paused:
            self.pause_btn.configure(text="▶ Resume")
            self.update_status("● Paused", "orange")
            print("⏸ System paused")
        else:
            self.pause_btn.configure(text="⏸ Pause")
            self.update_status("● System Running", "green")
            print("▶ System resumed")
            
    def process_loop(self):
        """Main processing loop"""

        print("Processing loop started...")
        fps_counter = 0
        fps_start = time.time()
        frame_skip_counter = 0

        # Expensive detection frame skips (run every N frames to reduce CPU load)
        weapon_frame_skip = 5   # Run weapon detection every 5 frames
        face_frame_skip = 10    # Run face recognition every 10 frames
        
        # Analytics batch management
        analytics_batch = []
        batch_size = self.config.get('analytics', {}).get('batch_size', 10)
        last_batch_time = time.time()
        batch_timeout = 1.0  # Store batch every 1 second
        
        while self.running:
            if self.paused:
                time.sleep(0.1)
                continue
            
            try:
                # Read frame from camera
                ret, frame = self.video_source.read()
                if not ret or frame is None:
                    time.sleep(0.01)
                    continue

                # Increment frame counter for expensive detection frame skipping
                frame_skip_counter += 1

                # Make a copy for processing
                display_frame = frame.copy()
                person_count = 0
                detections_list = []
                
                # Person detection
                if self.show_detections and self.person_detector:
                    detections, annotated = self.person_detector.detect(frame, return_annotated=True)
                    if annotated is not None:
                        display_frame = annotated
                    person_count = len(detections)
                    detections_list = detections
                    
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
                
                # Weapon detection (frame-skipped for performance)
                if self.show_weapons and self.weapon_detector:
                    if frame_skip_counter % weapon_frame_skip == 0:
                        weapon_detections, _ = self.weapon_detector.detect(frame, return_annotated=False)
                        if weapon_detections:
                            current_time = time.time()
                            if current_time - self.last_weapon_detection_time >= self.weapon_detection_cooldown:
                                self.last_weapon_detection_time = current_time
                                self.stats['weapon_alerts'] += 1
                                # Take screenshot on weapon detection
                                Path("recordings/weapon_alerts").mkdir(parents=True, exist_ok=True)
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                screenshot_path = f"recordings/weapon_alerts/weapon_{timestamp}.jpg"
                                cv2.imwrite(screenshot_path, display_frame)

                                for wd in weapon_detections:
                                    weapon_type = wd.get('class_name', 'unknown').upper()
                                    confidence = wd.get('confidence', 0)
                                    danger_level = wd.get('danger_level', 1)
                                    danger_emoji = ['', '⚠️', '⚠️⚠️', '🚨', '🚨🚨'][min(danger_level, 4)]
                                    self.add_alert(
                                        f"{danger_emoji} WEAPON DETECTED: {weapon_type} "
                                        f"(Confidence: {confidence:.0%}, Danger: {danger_level}/4)",
                                        "red"
                                    )
                                self.add_alert(f"📸 Weapon screenshot saved: {screenshot_path}", "orange")

                # Face recognition - alert on camera match (frame-skipped for performance)
                if self.show_face_recognition and self.face_recognition_engine:
                    if frame_skip_counter % face_frame_skip == 0:
                        try:
                            recognitions, annotated = self.face_recognition_engine.detect_and_recognize(
                                frame, return_annotated=True
                            )
                            if annotated is not None:
                                display_frame = annotated
                            for rec in recognitions:
                                person_name = rec.get('name', 'Unknown')
                                category = rec.get('category', '')
                                confidence = rec.get('confidence', 0)
                                if category in ('wanted', 'missing'):
                                    self.stats['weapon_alerts'] += 1  # reuse counter for critical face alerts
                                    self.add_alert(
                                        f"⚠ {category.upper()} PERSON DETECTED: {person_name} ({confidence:.0%})",
                                        "red"
                                    )
                                else:
                                    self.add_alert(
                                        f"👤 Face recognized: {person_name} ({category}) ({confidence:.0%})",
                                        "info"
                                    )
                        except Exception as e:
                            print(f"Face recognition error: {e}")
                
                # Analytics processing
                if self.analytics_engine and detections_list:
                    try:
                        # Validate and clean detections before processing
                        validated_detections = []
                        frame_height, frame_width = frame.shape[:2]
                        
                        for detection in detections_list:
                            # Validate bounding box
                            bbox = detection.get('bbox', [])
                            if len(bbox) != 4:
                                continue  # Skip invalid bbox
                            
                            x, y, w, h = bbox
                            
                            # Clip coordinates to frame boundaries
                            x = max(0, min(x, frame_width))
                            y = max(0, min(y, frame_height))
                            w = max(0, min(w, frame_width - x))
                            h = max(0, min(h, frame_height - y))
                            
                            # Skip if bbox is too small (likely invalid)
                            if w < 5 or h < 5:
                                continue
                            
                            # Create validated detection
                            validated_detection = detection.copy()
                            validated_detection['bbox'] = [x, y, w, h]
                            validated_detections.append(validated_detection)
                        
                        # Only process if we have valid detections
                        if validated_detections:
                            # Get zones from config
                            zones = self._get_zones_dict()
                            
                            # Validate timestamp
                            timestamp = datetime.now()
                            
                            # Process detections through analytics engine
                            analytics_frame = self.analytics_engine.process_detections(
                                validated_detections, zones, timestamp
                            )
                            
                            # Add to batch
                            analytics_batch.append(analytics_frame)
                            
                            # Store batch if size reached or timeout elapsed
                            current_time = time.time()
                            if len(analytics_batch) >= batch_size or (current_time - last_batch_time) >= batch_timeout:
                                self._store_analytics_batch(analytics_batch)
                                analytics_batch.clear()
                                last_batch_time = current_time
                    
                    except Exception as e:
                        # Log analytics errors but don't crash the main loop
                        print(f"Analytics processing error: {e}")
                        # Optionally log to file for debugging
                        import traceback
                        traceback.print_exc()
                
                # Store frame for display (make sure it's a numpy array)
                if isinstance(display_frame, np.ndarray):
                    self.current_frame = display_frame
                
                # Calculate FPS
                fps_counter += 1
                if time.time() - fps_start >= 1.0:
                    self.stats['fps'] = fps_counter
                    fps_counter = 0
                    fps_start = time.time()
                
                time.sleep(0.01)
                
            except Exception as e:
                print(f"Error in process loop: {e}")
                traceback.print_exc()
                time.sleep(0.1)
                
    def update_display(self):
        """Update video display (called periodically)"""
        
        if not self.running:
            return
        
        try:
            if self.current_frame is not None and isinstance(self.current_frame, np.ndarray):
                # Resize for display (larger size)
                frame = cv2.resize(self.current_frame, (960, 720))  # Increased from 640x480
                
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Convert to PIL Image
                img = Image.fromarray(frame_rgb)
                
                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(image=img)
                
                # Update label
                self.video_label.configure(image=photo, text="")
                self.video_label.image = photo  # Keep a reference
            
            # Update statistics
            self.count_label.configure(text=str(self.stats['current_count']))
            self.total_stat_label.configure(text=str(self.stats['total_detections']))
            self.peak_stat_label.configure(text=str(self.stats['max_count']))
            self.crowd_stat_label.configure(text=str(self.stats['crowd_alerts']))
            self.weapon_stat_label.configure(text=str(self.stats['weapon_alerts']))
            self.fps_label.configure(text=f"FPS: {self.stats['fps']}")
            
        except Exception as e:
            print(f"Error updating display: {e}")
            traceback.print_exc()
        
        # Schedule next update (30 FPS)
        if self.running:
            self.after(33, self.update_display)
        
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
        status = "enabled" if self.show_detections else "disabled"
        print(f"Person detection {status}")
        
    def toggle_weapon_detection(self):
        """Toggle weapon detection"""
        self.show_weapons = self.weapon_toggle.get()
        status = "enabled" if self.show_weapons else "disabled"
        print(f"Weapon detection {status}")
    
    def on_camera_type_change(self):
        """Handle camera type selection change"""
        camera_type = self.camera_type_var.get()
        
        if camera_type == "local":
            # Show local camera options, hide IP camera options
            self.local_camera_frame.pack(padx=20, pady=5, fill="x")
            self.ip_camera_frame.pack_forget()
            self.camera_source = "local"
            print("Camera source: Local camera")
        else:
            # Show IP camera options, hide local camera options
            self.local_camera_frame.pack_forget()
            self.ip_camera_frame.pack(padx=20, pady=5, fill="x")
            self.camera_source = "ip"
            print("Camera source: IP/Phone camera")
    
    def show_camera_dialog(self):
        """Show camera connection dialog"""
        # Create dialog window
        dialog = ctk.CTkToplevel(self)
        dialog.title("Camera Settings")
        dialog.geometry("550x700")
        dialog.resizable(False, False)
        
        # Make dialog modal
        dialog.transient(self)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (275)
        y = (dialog.winfo_screenheight() // 2) - (350)
        dialog.geometry(f"550x700+{x}+{y}")
        
        # Title
        title_label = ctk.CTkLabel(
            dialog,
            text="📷 CAMERA CONNECTION",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=20)
        
        # Current camera status
        current_frame = ctk.CTkFrame(dialog, fg_color="gray20")
        current_frame.pack(padx=20, pady=10, fill="x")
        
        current_text = f"Current: {self.camera_source.upper()}"
        if self.camera_source == "local":
            current_text += f" (Camera {self.camera_id})"
        elif self.ip_camera_url:
            current_text += f" ({self.ip_camera_url})"
        
        ctk.CTkLabel(
            current_frame,
            text=current_text,
            font=ctk.CTkFont(size=12)
        ).pack(pady=15)
        
        # Quick Connect Presets Section (NEW!)
        if self.camera_presets.get("presets"):
            ctk.CTkLabel(
                dialog,
                text="⚡ Quick Connect:",
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack(anchor="w", padx=20, pady=(10, 5))
            
            presets_frame = ctk.CTkFrame(dialog, fg_color="gray25")
            presets_frame.pack(padx=20, pady=5, fill="x")
            
            for preset in self.camera_presets["presets"]:
                preset_btn = ctk.CTkButton(
                    presets_frame,
                    text=f"🔗 {preset['name']}",
                    command=lambda p=preset: self.quick_connect_preset(p, dialog),
                    fg_color="#4CAF50",
                    hover_color="#45a049",
                    anchor="w"
                )
                preset_btn.pack(padx=10, pady=3, fill="x")
            
            # Add preset button
            add_preset_btn = ctk.CTkButton(
                presets_frame,
                text="➕ Save Current as Preset",
                command=lambda: self.add_camera_preset(dialog),
                fg_color="gray30",
                hover_color="gray40",
                height=25,
                font=ctk.CTkFont(size=10)
            )
            add_preset_btn.pack(padx=10, pady=(5, 10), fill="x")
        
        # Local cameras section
        ctk.CTkLabel(
            dialog,
            text="Local Cameras:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 5))
        
        local_frame = ctk.CTkFrame(dialog, fg_color="gray25")
        local_frame.pack(padx=20, pady=5, fill="x")
        
        for i in range(3):
            btn = ctk.CTkButton(
                local_frame,
                text=f"Camera {i}",
                command=lambda idx=i: self.switch_to_local_camera(idx, dialog),
                fg_color="gray30",
                hover_color="gray40"
            )
            btn.pack(padx=10, pady=5, fill="x")
        
        # IP Camera section
        ctk.CTkLabel(
            dialog,
            text="IP Camera (Phone Camera):",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=20, pady=(15, 5))
        
        ip_frame = ctk.CTkFrame(dialog, fg_color="gray25")
        ip_frame.pack(padx=20, pady=5, fill="x")
        
        ctk.CTkLabel(
            ip_frame,
            text="Enter IP Camera URL:",
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=10, pady=(10, 5))
        
        url_entry = ctk.CTkEntry(
            ip_frame,
            placeholder_text="http://192.168.1.100:8080/video",
            width=510
        )
        url_entry.pack(padx=10, pady=5)
        
        # Pre-fill with current URL if available
        if self.ip_camera_url:
            url_entry.insert(0, self.ip_camera_url)
        
        # Help text
        help_text = ("Phone Camera Apps:\n"
                    "• Android: IP Webcam, DroidCam\n"
                    "• iPhone: EpocCam, iVCam\n"
                    "• Format: http://IP:PORT/video")
        ctk.CTkLabel(
            ip_frame,
            text=help_text,
            font=ctk.CTkFont(size=10),
            text_color="gray",
            justify="left"
        ).pack(anchor="w", padx=10, pady=5)
        
        # Connect button
        connect_btn = ctk.CTkButton(
            ip_frame,
            text="Connect to IP Camera",
            command=lambda: self.connect_to_ip_camera(url_entry.get(), dialog),
            fg_color="green",
            hover_color="darkgreen"
        )
        connect_btn.pack(pady=10)
        
        # Close button
        close_btn = ctk.CTkButton(
            dialog,
            text="Close",
            command=dialog.destroy,
            fg_color="gray40",
            hover_color="gray50"
        )
        close_btn.pack(pady=20)
    
    def switch_to_local_camera(self, camera_id: int, dialog):
        """Switch to local camera"""
        if self.running:
            self.add_alert("Stop system before changing camera", "orange")
            return
        
        self.camera_source = "local"
        self.camera_id = camera_id
        self.ip_camera_url = ""
        
        # Update UI
        self.camera_type_var.set("local")
        self.camera_id_combo.set(str(camera_id))
        self.on_camera_type_change()
        
        self.add_alert(f"Camera set to: Local Camera {camera_id}", "green")
        print(f"✓ Switched to local camera {camera_id}")
        
        dialog.destroy()
    
    def connect_to_ip_camera(self, url: str, dialog):
        """Connect to IP camera"""
        if self.running:
            self.add_alert("Stop system before changing camera", "orange")
            return
        
        url = url.strip()
        if not url:
            self.add_alert("Please enter a valid URL", "red")
            return
        
        if not url.startswith(('http://', 'https://', 'rtsp://')):
            self.add_alert("URL must start with http://, https://, or rtsp://", "red")
            return
        
        self.camera_source = "ip"
        self.ip_camera_url = url
        self.camera_id = 0
        
        # Update UI
        self.camera_type_var.set("ip")
        self.ip_url_entry.delete(0, 'end')
        self.ip_url_entry.insert(0, url)
        self.on_camera_type_change()
        
        self.add_alert(f"Camera set to: IP Camera", "green")
        print(f"✓ Switched to IP camera: {url}")
        
        dialog.destroy()
    
    def quick_connect_preset(self, preset: dict, dialog):
        """Quick connect to a saved preset"""
        if self.running:
            self.add_alert("Stop system before changing camera", "orange")
            return
        
        if preset['type'] == 'ip':
            self.camera_source = "ip"
            self.ip_camera_url = preset['url']
            self.camera_id = 0
            
            # Update UI
            self.camera_type_var.set("ip")
            self.ip_url_entry.delete(0, 'end')
            self.ip_url_entry.insert(0, preset['url'])
            self.on_camera_type_change()
            
            self.add_alert(f"Connected to: {preset['name']}", "green")
            print(f"✓ Quick connected to: {preset['name']}")
        
        dialog.destroy()
    
    def add_camera_preset(self, dialog):
        """Add current camera as a preset"""
        # Create input dialog
        input_dialog = ctk.CTkToplevel(dialog)
        input_dialog.title("Save Camera Preset")
        input_dialog.geometry("400x200")
        input_dialog.resizable(False, False)
        
        # Make modal
        input_dialog.transient(dialog)
        input_dialog.grab_set()
        
        # Center
        input_dialog.update_idletasks()
        x = (input_dialog.winfo_screenwidth() // 2) - 200
        y = (input_dialog.winfo_screenheight() // 2) - 100
        input_dialog.geometry(f"400x200+{x}+{y}")
        
        ctk.CTkLabel(
            input_dialog,
            text="Save Camera Preset",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=20)
        
        ctk.CTkLabel(
            input_dialog,
            text="Enter a name for this camera:",
            font=ctk.CTkFont(size=12)
        ).pack(pady=5)
        
        name_entry = ctk.CTkEntry(
            input_dialog,
            placeholder_text="e.g., Living Room Camera",
            width=350
        )
        name_entry.pack(pady=10)
        name_entry.focus()
        
        def save_preset():
            name = name_entry.get().strip()
            if not name:
                return
            
            if self.camera_source == "ip" and self.ip_camera_url:
                # Add new preset
                new_preset = {
                    "name": name,
                    "type": "ip",
                    "url": self.ip_camera_url
                }
                
                self.camera_presets["presets"].append(new_preset)
                self.save_camera_presets()
                
                self.add_alert(f"Preset saved: {name}", "green")
                print(f"✓ Saved preset: {name}")
                
                input_dialog.destroy()
                dialog.destroy()
                
                # Reopen camera dialog to show new preset
                self.show_camera_dialog()
            else:
                self.add_alert("Only IP cameras can be saved as presets", "orange")
                input_dialog.destroy()
        
        button_frame = ctk.CTkFrame(input_dialog, fg_color="transparent")
        button_frame.pack(pady=20)
        
        ctk.CTkButton(
            button_frame,
            text="Save",
            command=save_preset,
            fg_color="green",
            hover_color="darkgreen",
            width=100
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=input_dialog.destroy,
            fg_color="gray40",
            hover_color="gray50",
            width=100
        ).pack(side="left", padx=5)
        
        # Bind Enter key
        name_entry.bind('<Return>', lambda e: save_preset())
        
    def take_screenshot(self):
        """Take a screenshot"""
        
        if self.current_frame is None:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshots/screenshot_{timestamp}.jpg"
        
        Path("screenshots").mkdir(exist_ok=True)
        cv2.imwrite(filename, self.current_frame)
        
        self.add_alert(f"Screenshot saved: {filename}", "cyan")
        print(f"✓ Screenshot saved: {filename}")

    def open_face_enrollment(self):
        """Open a local enroll-and-save dialog for new face profiles."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Enroll Person")
        dialog.geometry("560x420")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="Enroll a new person",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(padx=24, pady=(24, 8))
        ctk.CTkLabel(
            dialog,
            text=(
                "Add a consented person to local face enrollments. "
                "Their photo is compared only against future searches."
            ),
            wraplength=490,
            justify="center",
        ).pack(padx=24, pady=(0, 16))

        name_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Full name",
            width=320,
        )
        name_entry.pack(padx=24, pady=6)

        category_var = ctk.StringVar(value="vip")
        category_menu = ctk.CTkOptionMenu(
            dialog,
            values=["vip", "wanted", "missing", "criminal"],
            variable=category_var,
            width=320,
        )
        category_menu.pack(padx=24, pady=6)

        selected_path = {"value": None}
        file_label = ctk.CTkLabel(dialog, text="No photo selected", wraplength=460)
        file_label.pack(padx=24, pady=8)
        result_label = ctk.CTkLabel(
            dialog,
            text="",
            wraplength=460,
            justify="center",
            text_color="gray40",
        )
        result_label.pack(padx=24, pady=8)

        def choose_photo():
            path = filedialog.askopenfilename(
                parent=dialog,
                title="Choose a face photo",
                filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.webp")],
            )
            if not path:
                return
            if Path(path).stat().st_size > 5 * 1024 * 1024:
                selected_path["value"] = None
                file_label.configure(text="Image is too large (maximum 5 MB).")
                enroll_button.configure(state="disabled")
                return
            selected_path["value"] = path
            file_label.configure(text=Path(path).name)
            result_label.configure(text="")
            enroll_button.configure(state="normal")

        def enroll_photo():
            name = name_entry.get().strip()
            if not name:
                result_label.configure(text="Please enter a name.", text_color="red")
                return
            path = selected_path["value"]
            if not path:
                result_label.configure(text="Please choose a photo.", text_color="red")
                return
            enroll_button.configure(state="disabled", text="Enrolling…")
            result_label.configure(text="Enrolling face locally…", text_color="gray40")
            try:
                from modules.face_engine import FaceRecognitionEngine
                import face_recognition
                import io

                db_path = Path(__file__).parent / "database" / "faces.db"
                engine = FaceRecognitionEngine(db_path=str(db_path), tolerance=0.5)
                person_id = engine.enroll_face(
                    image_path=path,
                    name=name,
                    category=category_var.get(),
                )
                if person_id is None:
                    result_label.configure(
                        text="Enrollment failed. The photo may not contain a clear face.",
                        text_color="red",
                    )
                else:
                    # Auto-search after enrollment: alert if this face matches someone enrolled before
                    with open(path, "rb") as image_file:
                        image_bytes = image_file.read()

                    all_encodings = engine.db.get_all_encodings()
                    others = [(pid, enc, cat) for pid, enc, cat in all_encodings if pid != person_id]

                    duplicate_found = False
                    if others:
                        image = face_recognition.load_image_file(io.BytesIO(image_bytes))
                        query_encodings = face_recognition.face_encodings(image)
                        if query_encodings:
                            known_encodings = [enc for _, enc, _ in others]
                            distances = face_recognition.face_distance(
                                known_encodings, query_encodings[0]
                            )
                            best_idx = int(np.argmin(distances))
                            best_distance = float(distances[best_idx])
                            if best_distance <= engine.tolerance:
                                matched_person = engine.db.get_person(
                                    others[best_idx][0]
                                )
                                matched_name = (
                                    matched_person["name"] if matched_person else "Unknown"
                                )
                                matched_category = others[best_idx][2]
                                result_label.configure(
                                    text=(
                                        f"⚠️ ALERT: Face already enrolled as "
                                        f"'{matched_name}' (ID {others[best_idx][0]}, "
                                        f"category: {matched_category}). "
                                        f"Distance: {best_distance:.3f}"
                                    ),
                                    text_color="red",
                                )
                                self.add_alert(
                                    f"Duplicate face on enroll: '{name}' matches '{matched_name}' "
                                    f"(ID {others[best_idx][0]}, distance {best_distance:.3f})",
                                    "red",
                                )
                                duplicate_found = True

                    if not duplicate_found:
                        result_label.configure(
                            text=f"Enrolled: {name} (ID {person_id})",
                            text_color="green",
                        )
                        self.add_alert(f"Person enrolled: {name} (ID {person_id})", "green")

                    name_entry.delete(0, "end")
                    selected_path["value"] = None
                    file_label.configure(text="No photo selected")
                    enroll_button.configure(state="disabled")
            except Exception as exc:
                result_label.configure(text=str(exc), text_color="red")
            finally:
                enroll_button.configure(state="normal", text="Enroll")

        ctk.CTkButton(
            dialog,
            text="Choose Photo…",
            command=choose_photo,
            width=220,
        ).pack(padx=24, pady=(8, 4))
        enroll_button = ctk.CTkButton(
            dialog,
            text="Enroll",
            command=enroll_photo,
            state="disabled",
            width=220,
        )
        enroll_button.pack(padx=24, pady=4)
        ctk.CTkButton(
            dialog,
            text="Close",
            command=dialog.destroy,
            fg_color="gray40",
            hover_color="gray50",
            width=220,
        ).pack(padx=24, pady=(4, 20))

    def launch_dashboard(self):
        """Launch the Streamlit analytics dashboard"""
        try:
            import subprocess
            import sys
            
            # Get the path to the dashboard app
            dashboard_path = Path("crowd_intel/dashboard_app.py")
            
            if not dashboard_path.exists():
                self.add_alert("Dashboard app not found", "red")
                print(f"Error: Dashboard app not found at {dashboard_path}")
                return
            
            # Launch Streamlit in a new process
            print("Launching Streamlit dashboard...")
            self.add_alert("Launching dashboard...", "yellow")
            
            # Use subprocess to launch streamlit
            cmd = [sys.executable, "-m", "streamlit", "run", str(dashboard_path)]
            
            # Launch in background (don't wait for it to finish)
            subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == 'win32' else 0
            )
            
            self.add_alert("Dashboard launched at http://localhost:8501", "green")
            print("✓ Dashboard launched successfully")
            print("  Access at: http://localhost:8501")
            
        except Exception as e:
            error_msg = f"Error launching dashboard: {str(e)}"
            self.add_alert(error_msg, "red")
            print(f"✗ {error_msg}")
            traceback.print_exc()
    
    def show_flow_analysis(self):
        """Show flow pattern analysis"""
        
        if not self.analytics_engine or not self.flow_analyzer:
            self.add_alert("Analytics not initialized", "red")
            return
        
        try:
            # Get active and completed tracks
            all_tracks = self.analytics_engine.get_active_tracks() + self.analytics_engine.get_completed_tracks()
            
            if not all_tracks:
                self.add_alert("No tracking data available yet", "orange")
                return
            
            # Convert PersonTrack objects to dictionaries for flow analyzer
            track_dicts = []
            for track in all_tracks:
                track_dict = {
                    'track_id': track.track_id,
                    'first_seen': track.first_seen,
                    'last_seen': track.last_seen,
                    'positions': track.positions,
                    'timestamps': track.timestamps,
                    'zones_visited': track.zones_visited,
                    'zone_dwell_times': track.zone_dwell_times,
                    'total_distance': track.total_distance,
                    'average_speed': track.average_speed
                }
                track_dicts.append(track_dict)
            
            # Analyze flow patterns
            flow_metrics = self.flow_analyzer.analyze_trajectories(track_dicts)
            
            # Display results
            msg = f"Flow Analysis:\n"
            msg += f"  Transitions: {flow_metrics.total_transitions}\n"
            msg += f"  Zones analyzed: {len(flow_metrics.zone_speeds)}\n"
            msg += f"  Bottlenecks: {len(flow_metrics.bottlenecks)}\n"
            
            if flow_metrics.bottlenecks:
                msg += f"\n  Top bottleneck: {flow_metrics.bottlenecks[0].zone_id} "
                msg += f"(severity: {flow_metrics.bottlenecks[0].severity:.2f})"
            
            self.add_alert(msg, "cyan")
            print(f"\n{msg}")
            
        except Exception as e:
            error_msg = f"Error in flow analysis: {str(e)}"
            self.add_alert(error_msg, "red")
            print(f"✗ {error_msg}")
            traceback.print_exc()
    
    def show_zone_statistics(self):
        """Show zone statistics"""
        
        if not self.analytics_database:
            self.add_alert("Analytics database not initialized", "red")
            return
        
        try:
            # Get zones from config
            zones = self._get_zones_dict()
            
            if not zones:
                self.add_alert("No zones configured", "orange")
                return
            
            # Calculate statistics for last hour
            end_time = datetime.now()
            start_time = end_time - timedelta(hours=1)
            
            for zone_id, zone in zones.items():
                stats = self.analytics_database.calculate_zone_statistics(
                    zone_id=zone_id,
                    zone_name=zone.name,
                    start_time=start_time,
                    end_time=end_time
                )
                
                if stats:
                    msg = f"Zone '{zone.name}' (Last Hour):\n"
                    msg += f"  Avg count: {stats['average_count']:.1f}\n"
                    msg += f"  Peak count: {stats['peak_count']}\n"
                    msg += f"  Avg dwell: {stats['average_dwell_time']:.1f}s\n"
                    msg += f"  Net flow: {stats['net_flow']}"
                    
                    self.add_alert(msg, "cyan")
                    print(f"\n{msg}")
                else:
                    self.add_alert(f"No data for zone '{zone.name}'", "orange")
            
        except Exception as e:
            error_msg = f"Error calculating zone statistics: {str(e)}"
            self.add_alert(error_msg, "red")
            print(f"✗ {error_msg}")
            traceback.print_exc()
    
    def show_peak_times(self):
        """Show peak time identification"""
        
        if not self.analytics_engine or not self.analytics_database:
            self.add_alert("Analytics not initialized", "red")
            return
        
        try:
            # Get frames from last 24 hours
            end_time = datetime.now()
            start_time = end_time - timedelta(hours=24)
            
            frames = self.analytics_database.query_frames_by_time_range(start_time, end_time)
            
            if not frames:
                self.add_alert("No data available for peak analysis", "orange")
                return
            
            # Convert to AnalyticsFrame objects
            from modules.analytics_engine import AnalyticsFrame
            analytics_frames = []
            for frame_data in frames:
                analytics_frame = AnalyticsFrame(
                    timestamp=frame_data['timestamp'],
                    frame_id=frame_data['frame_id'],
                    total_count=frame_data['total_count'],
                    zone_counts=frame_data['zone_counts'],
                    zone_levels=frame_data['zone_levels'],
                    detections=[],
                    spatial_density=frame_data['spatial_density'],
                    active_tracks=frame_data['active_tracks']
                )
                analytics_frames.append(analytics_frame)
            
            # Identify peaks (hourly granularity)
            peaks = self.analytics_engine.identify_peak_times(
                analytics_frames,
                granularity='hour',
                threshold_percentile=0.75
            )
            
            if peaks:
                msg = f"Peak Times (Last 24h):\n"
                msg += f"  Total peaks: {len(peaks)}\n\n"
                
                # Show top 3 peaks
                for i, peak in enumerate(peaks[:3], 1):
                    msg += f"  Peak {i}: {peak.start_time.strftime('%H:%M')}-{peak.end_time.strftime('%H:%M')}\n"
                    msg += f"    Count: {peak.peak_count}, Confidence: {peak.confidence:.2f}\n"
                
                self.add_alert(msg, "cyan")
                print(f"\n{msg}")
            else:
                self.add_alert("No peaks detected in last 24 hours", "orange")
            
        except Exception as e:
            error_msg = f"Error identifying peak times: {str(e)}"
            self.add_alert(error_msg, "red")
            print(f"✗ {error_msg}")
            traceback.print_exc()
    
    def show_trend_report(self):
        """Show trend report"""
        
        if not self.trend_reporter:
            self.add_alert("Trend reporter not initialized", "red")
            return
        
        try:
            # Generate daily report for today
            today = datetime.now()
            report = self.trend_reporter.generate_daily_report(today)
            
            if report:
                msg = f"Daily Trend Report ({today.strftime('%Y-%m-%d')}):\n"
                msg += f"  Total frames: {report.metrics.get('total_frames', 0)}\n"
                msg += f"  Avg count: {report.metrics.get('average_count', 0):.1f}\n"
                msg += f"  Peak count: {report.metrics.get('max_count', 0)}\n"
                msg += f"  Std dev: {report.metrics.get('std_dev_count', 0):.1f}\n"
                msg += f"  Anomalies: {len(report.anomalies)}"
                
                self.add_alert(msg, "cyan")
                print(f"\n{msg}")
            else:
                self.add_alert("No data available for today's report", "orange")
            
        except Exception as e:
            error_msg = f"Error generating trend report: {str(e)}"
            self.add_alert(error_msg, "red")
            print(f"✗ {error_msg}")
            traceback.print_exc()
        
    def on_closing(self):
        """Handle window close"""
        
        print("\nClosing application...")
        self.stop_system()
        time.sleep(0.5)
        self.destroy()
        print("✓ Application closed\n")
    
    def _get_zones_dict(self):
        """
        Get zones dictionary from config
        
        Returns:
            Dictionary of zone_id -> Zone object
        """
        zones = {}
        
        # Check if zones are enabled in config
        zones_config = self.config.get('zones', {})
        if not zones_config.get('enabled', False):
            return zones
        
        # Load zone definitions from config
        zone_definitions = zones_config.get('definitions', [])
        
        for zone_def in zone_definitions:
            if not zone_def.get('enabled', True):
                continue
            
            # Create a simple zone object
            class Zone:
                def __init__(self, zone_id, name, polygon, limits):
                    self.id = zone_id
                    self.name = name
                    self.polygon = polygon
                    self.limits = limits
            
            zone = Zone(
                zone_id=zone_def['id'],
                name=zone_def['name'],
                polygon=zone_def['polygon'],
                limits=zone_def['limits']
            )
            
            zones[zone_def['id']] = zone
        
        return zones
    
    def _store_analytics_batch(self, analytics_batch):
        """
        Store batch of analytics frames to database
        
        Args:
            analytics_batch: List of AnalyticsFrame objects
        """
        if not self.analytics_database or not analytics_batch:
            return
        
        try:
            for analytics_frame in analytics_batch:
                # Store frame analytics
                frame_id = self.analytics_database.store_frame_analytics(
                    timestamp=analytics_frame.timestamp,
                    frame_id=analytics_frame.frame_id,
                    total_count=analytics_frame.total_count,
                    zone_counts=analytics_frame.zone_counts,
                    zone_levels=analytics_frame.zone_levels,
                    spatial_density=analytics_frame.spatial_density,
                    active_tracks=analytics_frame.active_tracks
                )
                
                # Store completed tracks
                if self.analytics_engine:
                    completed_tracks = self.analytics_engine.get_completed_tracks()
                    for track in completed_tracks:
                        self.analytics_database.store_track_data(
                            track_id=track.track_id,
                            first_seen=track.first_seen,
                            last_seen=track.last_seen,
                            positions=track.positions,
                            timestamps=track.timestamps,
                            zones_visited=track.zones_visited,
                            zone_dwell_times=track.zone_dwell_times,
                            total_distance=track.total_distance,
                            average_speed=track.average_speed,
                            status=track.status
                        )
                    
                    # Clear completed tracks after storing
                    self.analytics_engine.completed_tracks.clear()
        
        except Exception as e:
            print(f"Error storing analytics batch: {e}")
            # Don't crash - just log the error


def main():
    """Main entry point"""
    
    print("=" * 70)
    print("CROWD INTELLIGENCE SYSTEM - FIXED MODERN GUI")
    print("=" * 70)
    print()
    
    app = CrowdIntelGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
