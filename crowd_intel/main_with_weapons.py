"""
Crowd Intelligence System with Weapon Detection
"""
import cv2
import json
import os
from dotenv import load_dotenv
from modules.video_source import VideoSource
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.weapon_detector import WeaponDetector
from modules.alert_manager import CrowdAlertManager, WeaponAlertManager
import time


class CrowdIntelligenceSystemWithWeapons:
    """Main application class with weapon detection"""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize the system"""
        print("=" * 60)
        print("CROWD INTELLIGENCE SYSTEM + WEAPON DETECTION")
        print("=" * 60)
        
        load_dotenv()
        self.config = self._load_config(config_path)
        
        self.video_source = None
        self.person_detector = None
        self.weapon_detector = None
        self.crowd_analyzer = None
        self.crowd_alert_manager = None
        self.weapon_alert_manager = None
        self.running = False
        
        # Performance settings
        self.skip_frames = 2  # Process every 2nd frame
        self.weapon_check_interval = 5  # Check weapons every 5 frames
        self.frame_counter = 0
        
        # Display settings
        self.display_scale = 2.0  # Scale up display (2x larger)
    
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            print(f"✓ Configuration loaded")
            return config
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}
    
    def initialize(self) -> bool:
        """Initialize all components"""
        print("\nInitializing components...")
        
        try:
            detection_config = self.config.get('detection', {})
            camera_config = self.config.get('cameras', {})
            alert_config = self.config.get('alerts', {})
            
            # Video source
            camera_id = int(os.getenv('DEFAULT_CAMERA', 0))
            resolution = tuple(camera_config.get('default_resolution', [320, 240]))
            
            print(f"\n1. Video source (Camera {camera_id}, {resolution[0]}x{resolution[1]})...")
            self.video_source = VideoSource(camera_id, resolution)
            if not self.video_source.start():
                print("✗ Failed to start video source")
                return False
            
            # Person detector
            model_path = detection_config.get('model', 'yolov8n.pt')
            confidence = detection_config.get('confidence_threshold', 0.5)
            use_gpu = detection_config.get('use_gpu', False)
            
            print(f"\n2. Person detector ({model_path})...")
            self.person_detector = PersonDetector(model_path, confidence, use_gpu)
            if not self.person_detector.load_model():
                print("✗ Failed to load person detector")
                return False
            
            # Weapon detector
            print(f"\n3. Weapon detector ({model_path})...")
            self.weapon_detector = WeaponDetector(model_path, confidence, use_gpu)
            if not self.weapon_detector.load_model():
                print("✗ Failed to load weapon detector")
                return False
            
            # Crowd analyzer
            crowd_limits = alert_config.get('crowd_limits', {})
            safe = crowd_limits.get('safe', 5)
            warning = crowd_limits.get('warning', 10)
            critical = crowd_limits.get('critical', 20)
            
            print(f"\n4. Crowd analyzer (Safe: ≤{safe}, Warning: ≤{warning})...")
            self.crowd_analyzer = CrowdAnalyzer(safe, warning, critical)
            
            # Alert managers
            print(f"\n5. Alert managers...")
            self.crowd_alert_manager = CrowdAlertManager()
            self.weapon_alert_manager = WeaponAlertManager()
            
            print("\n" + "=" * 60)
            print("✓ READY - Person Detection + Weapon Detection")
            print("=" * 60)
            
            return True
            
        except Exception as e:
            print(f"\n✗ Initialization failed: {e}")
            return False
    
    def run(self):
        """Run the main application loop"""
        if not self.initialize():
            print("\nFailed to initialize. Exiting.")
            return
        
        print("\nStarting detection loop...")
        print("Press 'q' to quit, 's' to screenshot, 'a' to view alerts")
        print("Press 'w' to view weapon statistics")
        print("Press '+/-' to adjust frame skip, '[/]' to adjust display size")
        print("-" * 60)
        
        self.running = True
        last_person_detections = []
        last_annotated = None
        
        try:
            while self.running:
                ret, frame = self.video_source.read()
                
                if not ret or frame is None:
                    continue
                
                self.frame_counter += 1
                
                # Process every Nth frame only
                if self.frame_counter % self.skip_frames == 0:
                    # Detect persons
                    person_detections, annotated_frame = self.person_detector.detect(frame, return_annotated=True)
                    last_person_detections = person_detections
                    
                    # Analyze crowd
                    analysis = self.crowd_analyzer.analyze(person_detections)
                    
                    # Check for crowd alerts
                    if self.frame_counter % 60 == 0:
                        self.crowd_alert_manager.check_crowd_level(analysis)
                    
                    # Check for weapons (less frequently for performance)
                    if self.frame_counter % self.weapon_check_interval == 0:
                        weapon_detections, weapon_frame = self.weapon_detector.detect(annotated_frame, return_annotated=True)
                        
                        if weapon_detections:
                            # Save screenshot
                            screenshot_path = self.weapon_detector.save_screenshot(weapon_frame, weapon_detections[0])
                            
                            # Create alerts
                            self.weapon_alert_manager.check_weapon_detection(weapon_detections, screenshot_path)
                            
                            annotated_frame = weapon_frame
                    
                    # Draw crowd info
                    self._draw_crowd_info(annotated_frame, analysis)
                    
                    last_annotated = annotated_frame
                else:
                    # Reuse last frame
                    if last_annotated is not None:
                        annotated_frame = last_annotated
                    else:
                        annotated_frame = frame
                
                # Scale up for display
                display_frame = cv2.resize(annotated_frame, None, 
                                          fx=self.display_scale, 
                                          fy=self.display_scale, 
                                          interpolation=cv2.INTER_LINEAR)
                
                # Display frame
                cv2.imshow('Crowd Intelligence + Weapon Detection', display_frame)
                
                # Handle keyboard (1ms wait for responsiveness)
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("\nShutting down...")
                    break
                elif key == ord('s'):
                    self._save_screenshot(annotated_frame)
                elif key == ord('a'):
                    self._print_alerts()
                elif key == ord('w'):
                    self._print_weapon_stats()
                elif key == ord('+') or key == ord('='):
                    self.skip_frames = max(1, self.skip_frames - 1)
                    print(f"\n→ Processing every {self.skip_frames} frame(s)")
                elif key == ord('-') or key == ord('_'):
                    self.skip_frames = min(5, self.skip_frames + 1)
                    print(f"\n→ Processing every {self.skip_frames} frame(s)")
                elif key == ord('['):
                    self.display_scale = max(1.0, self.display_scale - 0.5)
                    print(f"\n→ Display scale: {self.display_scale}x")
                elif key == ord(']'):
                    self.display_scale = min(4.0, self.display_scale + 0.5)
                    print(f"\n→ Display scale: {self.display_scale}x")
                
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cleanup()
    
    def _draw_crowd_info(self, frame, analysis: dict):
        """Draw crowd information on frame"""
        count = analysis['count']
        status = analysis['status']
        level = analysis['level']
        
        colors = [(0, 255, 0), (0, 255, 255), (0, 0, 255)]
        color = colors[level]
        
        # Info text
        info_text = f"People: {count} | {status}"
        cv2.putText(frame, info_text, (10, frame.shape[0] - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Skip frames indicator
        skip_text = f"Skip: 1/{self.skip_frames}"
        cv2.putText(frame, skip_text, (10, frame.shape[0] - 45),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Weapon detection indicator
        weapon_text = "Weapon Check: ON"
        cv2.putText(frame, weapon_text, (10, frame.shape[0] - 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 255), 1)
    
    def _save_screenshot(self, frame):
        """Save screenshot"""
        os.makedirs('recordings', exist_ok=True)
        filename = f"recordings/screenshot_{int(time.time())}.jpg"
        cv2.imwrite(filename, frame)
        print(f"✓ Screenshot saved: {filename}")
    
    def _print_alerts(self):
        """Print recent alerts"""
        print("\n" + "=" * 60)
        print("RECENT ALERTS (Last 60 seconds)")
        print("=" * 60)
        
        crowd_alerts = self.crowd_alert_manager.get_recent_alerts(60)
        weapon_alerts = self.weapon_alert_manager.get_recent_alerts(60)
        
        all_alerts = sorted(crowd_alerts + weapon_alerts, key=lambda a: a.timestamp)
        
        if not all_alerts:
            print("No recent alerts")
        else:
            for alert in all_alerts[-10:]:
                print(alert)
        
        crowd_stats = self.crowd_alert_manager.get_statistics()
        weapon_stats = self.weapon_alert_manager.get_weapon_statistics()
        
        print(f"\nCrowd Alerts: {crowd_stats['total']} | Critical: {crowd_stats['critical']} | Warning: {crowd_stats['warning']}")
        print(f"Weapon Alerts: {weapon_stats['total_weapon_alerts']} | Critical: {weapon_stats['critical_alerts']}")
        print("=" * 60 + "\n")
    
    def _print_weapon_stats(self):
        """Print weapon detection statistics"""
        print("\n" + "=" * 60)
        print("WEAPON DETECTION STATISTICS")
        print("=" * 60)
        
        detector_stats = self.weapon_detector.get_statistics()
        alert_stats = self.weapon_alert_manager.get_weapon_statistics()
        
        print(f"\nTotal Detections: {detector_stats['total_detections']}")
        print(f"Total Alerts: {alert_stats['total_weapon_alerts']}")
        print(f"Critical Alerts: {alert_stats['critical_alerts']}")
        print(f"Warning Alerts: {alert_stats['warning_alerts']}")
        
        if detector_stats['by_type']:
            print("\nDetections by Type:")
            for weapon_type, count in detector_stats['by_type'].items():
                print(f"  - {weapon_type}: {count}")
        
        print(f"\nScreenshots saved to: {detector_stats['screenshot_dir']}")
        print("=" * 60 + "\n")
    
    def cleanup(self):
        """Cleanup resources"""
        print("\nCleaning up...")
        
        if self.video_source:
            self.video_source.stop()
        
        cv2.destroyAllWindows()
        
        print("✓ Cleanup complete")


def main():
    """Main entry point"""
    app = CrowdIntelligenceSystemWithWeapons()
    app.run()


if __name__ == "__main__":
    main()
