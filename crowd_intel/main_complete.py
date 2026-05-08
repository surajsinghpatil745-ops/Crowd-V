"""
Crowd Intelligence System - COMPLETE
All Features: Person Detection + Weapons + Zones + Face Recognition
"""
import cv2
import json
import os
from dotenv import load_dotenv
from modules.video_source import VideoSource
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.weapon_detector import WeaponDetector
from modules.zone_manager import ZoneManager, Zone, ZoneAlertManager
from modules.face_engine import FaceRecognitionEngine, FaceAlertManager, FACE_RECOGNITION_AVAILABLE
from modules.alert_manager import CrowdAlertManager, WeaponAlertManager
import time


class CrowdIntelligenceSystemComplete:
    """Complete system with all features"""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize the complete system"""
        print("=" * 70)
        print("CROWD INTELLIGENCE SYSTEM - COMPLETE EDITION")
        print("Person Detection + Weapons + Zones + Face Recognition")
        print("=" * 70)
        
        load_dotenv()
        self.config = self._load_config(config_path)
        
        # Components
        self.video_source = None
        self.person_detector = None
        self.weapon_detector = None
        self.zone_manager = None
        self.face_engine = None
        self.crowd_analyzer = None
        
        # Alert managers
        self.crowd_alert_manager = None
        self.weapon_alert_manager = None
        self.zone_alert_manager = None
        self.face_alert_manager = None
        
        self.running = False
        
        # Performance settings
        self.skip_frames = 2
        self.weapon_check_interval = 5
        self.face_check_interval = 3
        self.frame_counter = 0
        
        # Display settings
        self.display_scale = 2.0
        self.show_zones = True
        self.show_legend = True
        self.show_faces = True
        
        # Feature flags
        self.face_recognition_enabled = FACE_RECOGNITION_AVAILABLE
    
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
        print("\nInitializing complete system...")
        
        try:
            detection_config = self.config.get('detection', {})
            camera_config = self.config.get('cameras', {})
            alert_config = self.config.get('alerts', {})
            zone_config = self.config.get('zones', {})
            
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
            
            # Zone manager
            print(f"\n4. Zone manager...")
            if zone_config.get('enabled', False):
                if zone_config.get('auto_create_grid', False):
                    self.zone_manager = ZoneManager()
                    rows = zone_config.get('grid_rows', 2)
                    cols = zone_config.get('grid_cols', 2)
                    self.zone_manager.create_grid_zones(resolution[0], resolution[1], rows, cols)
                    print(f"  ✓ Created {rows}x{cols} grid zones")
                else:
                    zone_defs = zone_config.get('definitions', [])
                    zones = []
                    for zdef in zone_defs:
                        zone = Zone(
                            id=zdef['id'],
                            name=zdef['name'],
                            polygon=zdef['polygon'],
                            limits=zdef['limits'],
                            enabled=zdef.get('enabled', True)
                        )
                        zones.append(zone)
                    self.zone_manager = ZoneManager(zones)
                    print(f"  ✓ Loaded {len(zones)} zones from config")
            else:
                self.zone_manager = ZoneManager()
                print("  ⚠️  Zone monitoring disabled")
            
            # Face recognition
            print(f"\n5. Face recognition engine...")
            if FACE_RECOGNITION_AVAILABLE:
                self.face_engine = FaceRecognitionEngine(
                    db_path="database/faces.db",
                    tolerance=0.6,
                    model="hog"
                )
                known_faces = self.face_engine.load_known_faces()
                print(f"  ✓ Loaded {known_faces} known faces")
                if known_faces == 0:
                    print("  ⚠️  No faces enrolled. Use 'python enroll_face.py' to add faces")
            else:
                print("  ⚠️  Face recognition disabled - library not installed")
                print("     Install with: pip install face-recognition")
                self.face_recognition_enabled = False
            
            # Crowd analyzer
            crowd_limits = alert_config.get('crowd_limits', {})
            safe = crowd_limits.get('safe', 5)
            warning = crowd_limits.get('warning', 10)
            critical = crowd_limits.get('critical', 20)
            
            print(f"\n6. Crowd analyzer (Safe: ≤{safe}, Warning: ≤{warning})...")
            self.crowd_analyzer = CrowdAnalyzer(safe, warning, critical)
            
            # Alert managers
            print(f"\n7. Alert managers...")
            self.crowd_alert_manager = CrowdAlertManager()
            self.weapon_alert_manager = WeaponAlertManager()
            self.zone_alert_manager = ZoneAlertManager()
            if self.face_recognition_enabled:
                self.face_alert_manager = FaceAlertManager()
            
            print("\n" + "=" * 70)
            print("✓ COMPLETE SYSTEM READY")
            print("=" * 70)
            print("\nActive Features:")
            print("  ✓ Person Detection")
            print("  ✓ Weapon Detection")
            print(f"  {'✓' if zone_config.get('enabled') else '✗'} Zone Management")
            print(f"  {'✓' if self.face_recognition_enabled else '✗'} Face Recognition")
            print("=" * 70)
            
            return True
            
        except Exception as e:
            print(f"\n✗ Initialization failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def run(self):
        """Run the main application loop"""
        if not self.initialize():
            print("\nFailed to initialize. Exiting.")
            return
        
        print("\nStarting complete system...")
        print("\nKeyboard Controls:")
        print("  q - Quit")
        print("  s - Screenshot")
        print("  a - View all alerts")
        print("  w - Weapon statistics")
        print("  z - Zone statistics")
        print("  f - Face statistics")
        print("  t - Toggle zones")
        print("  r - Toggle face recognition")
        print("  l - Toggle legend")
        print("  +/- - Adjust speed")
        print("  [/] - Adjust display size")
        print("-" * 70)
        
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
                    
                    # Analyze zones
                    if self.zone_manager and self.show_zones:
                        zones = self.zone_manager.analyze_zones(person_detections)
                        
                        # Check for zone alerts
                        if self.frame_counter % 60 == 0:
                            zone_alerts = self.zone_alert_manager.check_zone_alerts(zones)
                            for alert in zone_alerts:
                                print(f"🗺️  ZONE: {alert['zone_name']} - {alert['level']} ({alert['person_count']} persons)")
                    
                    # Analyze overall crowd
                    analysis = self.crowd_analyzer.analyze(person_detections)
                    
                    # Check for crowd alerts
                    if self.frame_counter % 60 == 0:
                        self.crowd_alert_manager.check_crowd_level(analysis)
                    
                    # Check for weapons
                    if self.frame_counter % self.weapon_check_interval == 0:
                        weapon_detections, weapon_frame = self.weapon_detector.detect(annotated_frame, return_annotated=True)
                        
                        if weapon_detections:
                            screenshot_path = self.weapon_detector.save_screenshot(weapon_frame, weapon_detections[0])
                            self.weapon_alert_manager.check_weapon_detection(weapon_detections, screenshot_path)
                            annotated_frame = weapon_frame
                    
                    # Face recognition
                    if self.face_recognition_enabled and self.show_faces and self.frame_counter % self.face_check_interval == 0:
                        recognitions, face_frame = self.face_engine.detect_and_recognize(annotated_frame, return_annotated=True)
                        
                        if recognitions:
                            # Check for face alerts
                            face_alerts = self.face_alert_manager.check_face_alerts(recognitions)
                            
                            for alert in face_alerts:
                                print(f"👤 FACE: {alert['name']} ({alert['category'].upper()}) - {alert['confidence']:.0%}")
                                
                                # Save screenshot and record
                                screenshot = self.face_engine.save_detection_screenshot(face_frame, recognitions[0])
                                self.face_engine.record_detection(recognitions[0], screenshot)
                            
                            annotated_frame = face_frame
                    
                    # Draw zones
                    if self.zone_manager and self.show_zones:
                        zone_config = self.config.get('zones', {})
                        annotated_frame = self.zone_manager.draw_zones(
                            annotated_frame,
                            show_labels=zone_config.get('show_labels', True),
                            show_counts=zone_config.get('show_counts', True),
                            alpha=zone_config.get('overlay_alpha', 0.3)
                        )
                        
                        # Draw legend
                        if self.show_legend:
                            self.zone_manager.draw_zone_legend(annotated_frame, 10, 10)
                    
                    # Draw overall info
                    self._draw_info(annotated_frame, analysis)
                    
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
                cv2.imshow('Crowd Intelligence System - COMPLETE', display_frame)
                
                # Handle keyboard
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("\nShutting down...")
                    break
                elif key == ord('s'):
                    self._save_screenshot(annotated_frame)
                elif key == ord('a'):
                    self._print_all_alerts()
                elif key == ord('w'):
                    self._print_weapon_stats()
                elif key == ord('z'):
                    self._print_zone_stats()
                elif key == ord('f'):
                    self._print_face_stats()
                elif key == ord('t'):
                    self.show_zones = not self.show_zones
                    print(f"\n→ Zones: {'ON' if self.show_zones else 'OFF'}")
                elif key == ord('r'):
                    if self.face_recognition_enabled:
                        self.show_faces = not self.show_faces
                        print(f"\n→ Face Recognition: {'ON' if self.show_faces else 'OFF'}")
                    else:
                        print("\n⚠️  Face recognition not available")
                elif key == ord('l'):
                    self.show_legend = not self.show_legend
                    print(f"\n→ Legend: {'ON' if self.show_legend else 'OFF'}")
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
    
    def _draw_info(self, frame, analysis: dict):
        """Draw overall information on frame"""
        count = analysis['count']
        status = analysis['status']
        level = analysis['level']
        
        colors = [(0, 255, 0), (0, 255, 255), (0, 0, 255)]
        color = colors[level]
        
        # Info text
        info_text = f"Total: {count} | {status}"
        cv2.putText(frame, info_text, (10, frame.shape[0] - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # System status
        features = []
        if self.show_zones:
            features.append("Zones")
        features.append("Weapons")
        if self.face_recognition_enabled and self.show_faces:
            features.append("Faces")
        
        status_text = f"Active: {', '.join(features)}"
        cv2.putText(frame, status_text, (10, frame.shape[0] - 45),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    def _save_screenshot(self, frame):
        """Save screenshot"""
        os.makedirs('recordings', exist_ok=True)
        filename = f"recordings/screenshot_{int(time.time())}.jpg"
        cv2.imwrite(filename, frame)
        print(f"✓ Screenshot saved: {filename}")
    
    def _print_all_alerts(self):
        """Print all recent alerts"""
        print("\n" + "=" * 70)
        print("RECENT ALERTS (Last 60 seconds)")
        print("=" * 70)
        
        crowd_alerts = self.crowd_alert_manager.get_recent_alerts(60)
        weapon_alerts = self.weapon_alert_manager.get_recent_alerts(60)
        zone_alerts = self.zone_alert_manager.alert_history[-10:]
        
        all_alerts = []
        for alert in crowd_alerts:
            all_alerts.append(('CROWD', alert))
        for alert in weapon_alerts:
            all_alerts.append(('WEAPON', alert))
        for alert in zone_alerts:
            all_alerts.append(('ZONE', alert))
        
        if self.face_recognition_enabled:
            face_alerts = self.face_alert_manager.alert_history[-10:]
            for alert in face_alerts:
                all_alerts.append(('FACE', alert))
        
        if not all_alerts:
            print("No recent alerts")
        else:
            for alert_type, alert in all_alerts[-15:]:
                if alert_type == 'ZONE':
                    print(f"🗺️  ZONE: {alert['zone_name']} - {alert['level']} ({alert['person_count']} persons)")
                elif alert_type == 'FACE':
                    print(f"👤 FACE: {alert['name']} ({alert['category'].upper()}) - {alert['confidence']:.0%}")
                else:
                    print(f"{'👥' if alert_type == 'CROWD' else '🔫'} {alert}")
        
        print("=" * 70 + "\n")
    
    def _print_weapon_stats(self):
        """Print weapon statistics"""
        print("\n" + "=" * 70)
        print("WEAPON DETECTION STATISTICS")
        print("=" * 70)
        
        detector_stats = self.weapon_detector.get_statistics()
        alert_stats = self.weapon_alert_manager.get_weapon_statistics()
        
        print(f"\nTotal Detections: {detector_stats['total_detections']}")
        print(f"Total Alerts: {alert_stats['total_weapon_alerts']}")
        print(f"Critical Alerts: {alert_stats['critical_alerts']}")
        
        if detector_stats['by_type']:
            print("\nDetections by Type:")
            for weapon_type, count in detector_stats['by_type'].items():
                print(f"  - {weapon_type}: {count}")
        
        print("=" * 70 + "\n")
    
    def _print_zone_stats(self):
        """Print zone statistics"""
        print("\n" + "=" * 70)
        print("ZONE STATISTICS")
        print("=" * 70)
        
        if not self.zone_manager:
            print("Zone monitoring not enabled")
            print("=" * 70 + "\n")
            return
        
        stats = self.zone_manager.get_zone_statistics()
        
        print(f"\nTotal Zones: {stats['total_zones']}")
        print(f"Total Persons: {stats['total_persons']}")
        print(f"Critical Zones: {stats['critical_zones']}")
        
        print(f"\nZones by Level:")
        print(f"  🟢 Green: {stats['by_level']['green']}")
        print(f"  🟡 Yellow: {stats['by_level']['yellow']}")
        print(f"  🔴 Red: {stats['by_level']['red']}")
        print(f"  ⚫ Black: {stats['by_level']['black']}")
        
        print("=" * 70 + "\n")
    
    def _print_face_stats(self):
        """Print face recognition statistics"""
        print("\n" + "=" * 70)
        print("FACE RECOGNITION STATISTICS")
        print("=" * 70)
        
        if not self.face_recognition_enabled:
            print("Face recognition not available")
            print("Install with: pip install face-recognition")
            print("=" * 70 + "\n")
            return
        
        stats = self.face_engine.get_statistics()
        
        print(f"\nKnown Faces: {stats['known_faces']}")
        print(f"Total Detections: {stats['total_detections']}")
        
        if stats['by_category']:
            print("\nDetections by Category:")
            for category, count in stats['by_category'].items():
                emoji = {'missing': '🔍', 'wanted': '🚨', 'vip': '⭐'}
                print(f"  {emoji.get(category, '👤')} {category.upper()}: {count}")
        
        db_stats = stats['database']
        print(f"\nDatabase:")
        print(f"  Total Persons: {db_stats['total_persons']}")
        if db_stats['by_category']:
            for category, count in db_stats['by_category'].items():
                print(f"    {category}: {count}")
        
        print("=" * 70 + "\n")
    
    def cleanup(self):
        """Cleanup resources"""
        print("\nCleaning up...")
        
        if self.video_source:
            self.video_source.stop()
        
        cv2.destroyAllWindows()
        
        print("✓ Cleanup complete")


def main():
    """Main entry point"""
    app = CrowdIntelligenceSystemComplete()
    app.run()


if __name__ == "__main__":
    main()
