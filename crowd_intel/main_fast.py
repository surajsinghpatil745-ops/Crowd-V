"""
Crowd Intelligence System - Optimized Fast Version
"""
import cv2
import json
import os
from dotenv import load_dotenv
from modules.video_source import VideoSource
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.alert_manager import CrowdAlertManager
import time


class CrowdIntelligenceSystem:
    """Main application class - Optimized"""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize the system"""
        print("=" * 60)
        print("CROWD INTELLIGENCE SYSTEM - FAST MODE")
        print("=" * 60)
        
        load_dotenv()
        self.config = self._load_config(config_path)
        
        self.video_source = None
        self.detector = None
        self.crowd_analyzer = None
        self.alert_manager = None
        self.running = False
        
        # Performance settings
        self.skip_frames = 2  # Process every 2nd frame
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
            
            # Video source with lower resolution
            camera_id = int(os.getenv('DEFAULT_CAMERA', 0))
            resolution = tuple(camera_config.get('default_resolution', [320, 240]))
            
            print(f"\n1. Video source (Camera {camera_id}, {resolution[0]}x{resolution[1]})...")
            self.video_source = VideoSource(camera_id, resolution)
            if not self.video_source.start():
                print("✗ Failed to start video source")
                return False
            
            # Detector with fast model
            model_path = detection_config.get('model', 'yolov8n.pt')
            confidence = detection_config.get('confidence_threshold', 0.5)
            use_gpu = detection_config.get('use_gpu', False)
            
            print(f"\n2. Detector ({model_path})...")
            self.detector = PersonDetector(model_path, confidence, use_gpu)
            if not self.detector.load_model():
                print("✗ Failed to load detector")
                return False
            
            # Crowd analyzer
            crowd_limits = alert_config.get('crowd_limits', {})
            safe = crowd_limits.get('safe', 5)
            warning = crowd_limits.get('warning', 10)
            critical = crowd_limits.get('critical', 20)
            
            print(f"\n3. Crowd analyzer (Safe: ≤{safe}, Warning: ≤{warning})...")
            self.crowd_analyzer = CrowdAnalyzer(safe, warning, critical)
            
            # Alert manager
            print(f"\n4. Alert manager...")
            self.alert_manager = CrowdAlertManager()
            
            print("\n" + "=" * 60)
            print("✓ READY - Optimized for speed")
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
        
        print("\nStarting optimized loop...")
        print("Press 'q' to quit, 's' to screenshot, 'a' to view alerts")
        print("Press '+/-' to adjust frame skip, '[/]' to adjust display size")
        print("TIP: Processing every 2nd frame for better speed")
        print("-" * 60)
        
        self.running = True
        last_detections = []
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
                    detections, annotated_frame = self.detector.detect(frame, return_annotated=True)
                    last_detections = detections
                    last_annotated = annotated_frame
                    
                    # Analyze crowd
                    analysis = self.crowd_analyzer.analyze(detections)
                    
                    # Check for alerts (less frequently)
                    if self.frame_counter % 60 == 0:
                        self.alert_manager.check_crowd_level(analysis)
                    
                    # Draw crowd info
                    self._draw_crowd_info(annotated_frame, analysis)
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
                cv2.imshow('Crowd Intelligence System - FAST MODE', display_frame)
                
                # Handle keyboard (1ms wait for responsiveness)
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("\nShutting down...")
                    break
                elif key == ord('s'):
                    self._save_screenshot(annotated_frame)
                elif key == ord('a'):
                    self._print_alerts()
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
        info_text = f"Count: {count} | {status}"
        cv2.putText(frame, info_text, (10, frame.shape[0] - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Skip frames indicator
        skip_text = f"Skip: 1/{self.skip_frames}"
        cv2.putText(frame, skip_text, (10, frame.shape[0] - 45),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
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
        
        alerts = self.alert_manager.get_recent_alerts(60)
        
        if not alerts:
            print("No recent alerts")
        else:
            for alert in alerts[-10:]:
                print(alert)
        
        stats = self.alert_manager.get_statistics()
        print(f"\nTotal: {stats['total']} | Critical: {stats['critical']} | Warning: {stats['warning']}")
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
    app = CrowdIntelligenceSystem()
    app.run()


if __name__ == "__main__":
    main()
