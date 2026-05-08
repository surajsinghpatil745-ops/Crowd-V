"""
Crowd Intelligence System - Main Application
"""
import cv2
import json
import os
from dotenv import load_dotenv
from modules.video_source import VideoSource
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.alert_manager import CrowdAlertManager


class CrowdIntelligenceSystem:
    """Main application class"""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize the system"""
        print("=" * 60)
        print("CROWD INTELLIGENCE SYSTEM")
        print("=" * 60)
        
        # Load environment variables
        load_dotenv()
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.video_source = None
        self.detector = None
        self.crowd_analyzer = None
        self.alert_manager = None
        
        self.running = False
    
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            print(f"✓ Configuration loaded from {config_path}")
            return config
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}
    
    def initialize(self) -> bool:
        """Initialize all components"""
        print("\nInitializing components...")
        
        try:
            # Get configuration
            detection_config = self.config.get('detection', {})
            camera_config = self.config.get('cameras', {})
            alert_config = self.config.get('alerts', {})
            
            # Initialize video source
            camera_id = int(os.getenv('DEFAULT_CAMERA', 0))
            resolution = tuple(camera_config.get('default_resolution', [640, 480]))
            
            print(f"\n1. Initializing video source (Camera {camera_id})...")
            self.video_source = VideoSource(camera_id, resolution)
            if not self.video_source.start():
                print("✗ Failed to start video source")
                return False
            
            # Initialize detector
            model_path = detection_config.get('model', 'yolov8s.pt')
            confidence = detection_config.get('confidence_threshold', 0.5)
            use_gpu = detection_config.get('use_gpu', False)
            
            print(f"\n2. Initializing person detector...")
            self.detector = PersonDetector(model_path, confidence, use_gpu)
            if not self.detector.load_model():
                print("✗ Failed to load detector model")
                return False
            
            # Initialize crowd analyzer
            crowd_limits = alert_config.get('crowd_limits', {})
            safe = crowd_limits.get('safe', 5)
            warning = crowd_limits.get('warning', 10)
            critical = crowd_limits.get('critical', 20)
            
            print(f"\n3. Initializing crowd analyzer...")
            print(f"   Safe: ≤{safe} | Warning: ≤{warning} | Critical: >{warning}")
            self.crowd_analyzer = CrowdAnalyzer(safe, warning, critical)
            
            # Initialize alert manager
            print(f"\n4. Initializing alert manager...")
            self.alert_manager = CrowdAlertManager()
            
            print("\n" + "=" * 60)
            print("✓ ALL COMPONENTS INITIALIZED")
            print("=" * 60)
            
            return True
            
        except Exception as e:
            print(f"\n✗ Initialization failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def run(self):
        """Run the main application loop"""
        if not self.initialize():
            print("\nFailed to initialize system. Exiting.")
            return
        
        print("\nStarting main loop...")
        print("Press 'q' to quit, 's' to save screenshot, 'a' to view alerts")
        print("-" * 60)
        
        self.running = True
        frame_count = 0
        
        try:
            while self.running:
                # Read frame
                ret, frame = self.video_source.read()
                
                if not ret or frame is None:
                    continue
                
                frame_count += 1
                
                # Detect persons
                detections, annotated_frame = self.detector.detect(frame, return_annotated=True)
                
                # Analyze crowd
                analysis = self.crowd_analyzer.analyze(detections)
                
                # Check for alerts (every 30 frames to reduce spam)
                if frame_count % 30 == 0:
                    self.alert_manager.check_crowd_level(analysis)
                
                # Draw crowd info
                self._draw_crowd_info(annotated_frame, analysis)
                
                # Display frame
                cv2.imshow('Crowd Intelligence System', annotated_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("\nShutting down...")
                    break
                elif key == ord('s'):
                    self._save_screenshot(annotated_frame)
                elif key == ord('a'):
                    self._print_alerts()
                
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
        except Exception as e:
            print(f"\nError in main loop: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cleanup()
    
    def _draw_crowd_info(self, frame, analysis: dict):
        """Draw crowd information on frame"""
        count = analysis['count']
        status = analysis['status']
        level = analysis['level']
        
        # Choose color based on level
        colors = [(0, 255, 0), (0, 255, 255), (0, 0, 255)]  # Green, Yellow, Red
        color = colors[level]
        
        # Draw info box
        info_text = f"Count: {count} | Status: {status}"
        cv2.putText(frame, info_text, (10, frame.shape[0] - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    
    def _save_screenshot(self, frame):
        """Save screenshot"""
        os.makedirs('recordings', exist_ok=True)
        filename = f"recordings/screenshot_{int(cv2.getTickCount())}.jpg"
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
            for alert in alerts:
                print(alert)
        
        stats = self.alert_manager.get_statistics()
        print("\nStatistics:")
        print(f"  Total: {stats['total']}")
        print(f"  Critical: {stats['critical']}")
        print(f"  Warning: {stats['warning']}")
        print(f"  Info: {stats['info']}")
        print("=" * 60 + "\n")
    
    def cleanup(self):
        """Cleanup resources"""
        print("\nCleaning up...")
        
        if self.video_source:
            self.video_source.stop()
        
        cv2.destroyAllWindows()
        
        print("✓ Cleanup complete")
        print("\nThank you for using Crowd Intelligence System!")


def main():
    """Main entry point"""
    app = CrowdIntelligenceSystem()
    app.run()


if __name__ == "__main__":
    main()
